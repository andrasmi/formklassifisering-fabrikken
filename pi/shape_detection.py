"""
Formgjenkjenning med klassisk OpenCV: sirkel, trekant, firkant.

Bruk:
    python shape_detection.py --demo                # tegner egne testformer, trenger ingen bilder
    python shape_detection.py --image bilde.jpg     # kjører på et bilde
    python shape_detection.py --camera              # tar bilde med Pi-kameraet (picamera2)
    python shape_detection.py --image bilde.jpg --show   # viser vindu (ikke over SSH)

Resultatet lagres som resultat.png (bildet med markerte former)
og maske.png (svart/hvitt-bildet scriptet faktisk analyserer).
"""

import argparse
import math

import cv2
import numpy as np

MIN_AREA = 500  # ignorer konturer mindre enn dette (piksler^2), filtrerer bort støy
# Utsnitt som analyseres, som andel av bildet: (venstre, topp, høyre, bunn).
# (0.25, 0.25, 0.75, 0.75) = midtre halvdel. None = hele bildet.
CROP = (0.25, 0.25, 0.75, 0.75)

def make_demo_image():
    """Lager et syntetisk bilde: lys bakgrunn med mørk sirkel, trekant og firkant."""
    img = np.full((400, 600, 3), 230, np.uint8)
    cv2.circle(img, (100, 200), 60, (40, 40, 40), -1)
    tri = np.array([[260, 270], [360, 270], [310, 150]])
    cv2.fillPoly(img, [tri], (40, 40, 40))
    cv2.rectangle(img, (440, 140), (540, 240), (40, 40, 40), -1)
    # litt støy, så det ligner mer på et ekte kamerabilde
    noise = np.random.randint(-12, 12, img.shape, dtype=np.int16)
    return np.clip(img.astype(np.int16) + noise, 0, 255).astype(np.uint8)


def capture_from_pi_camera():
    """Tar ett bilde med Pi-kameraet. Krever picamera2 (følger med Raspberry Pi OS)."""
    from picamera2 import Picamera2

    cam = Picamera2()
    cam.configure(cam.create_still_configuration())
    cam.start()
    frame = cam.capture_array()
    cam.stop()
    return cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)


def preprocess(img):
    """Gjør bildet om til en svart/hvit maske der formene er hvite."""
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    blur = cv2.GaussianBlur(gray, (5, 5), 0)

    # Otsu velger terskelen automatisk ut fra lysstyrken i bildet
    _, mask = cv2.threshold(blur, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

    # Formene skal være hvite på svart bunn. Hvis kantene i bildet er hvite
    # (lys bakgrunn), er masken snudd, og da inverterer vi den.
    border = np.concatenate([mask[0, :], mask[-1, :], mask[:, 0], mask[:, -1]])
    if border.mean() > 127:
        mask = cv2.bitwise_not(mask)

    # Fjerner små prikker (open) og tetter små hull (close)
    kernel = np.ones((5, 5), np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
    return mask


def classify(contour):
    """Returnerer (formnavn, antall_hjørner, sirkularitet) for én kontur."""
    area = cv2.contourArea(contour)
    perimeter = cv2.arcLength(contour, True)

    # Forenkler konturen til få hjørnepunkter. Lavere faktor = flere hjørner.
    approx = cv2.approxPolyDP(contour, 0.04 * perimeter, True)
    corners = len(approx)

    # Sirkularitet: 1.0 for perfekt sirkel, ca. 0.78 for kvadrat, ca. 0.60 for trekant
    circularity = 4 * math.pi * area / (perimeter ** 2) if perimeter > 0 else 0

    if corners == 3:
        name = "trekant"
    elif corners == 4:
        name = "firkant"
    elif corners > 4 and circularity > 0.80:
        name = "sirkel"
    else:
        name = "ukjent"
    return name, corners, circularity


def detect(img):
    if CROP is not None:
        h, w = img.shape[:2]
        x1, y1 = int(CROP[0] * w), int(CROP[1] * h)
        x2, y2 = int(CROP[2] * w), int(CROP[3] * h)
        img = img[y1:y2, x1:x2]

    mask = preprocess(img)
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    results = []
    out = img.copy()
    for c in contours:
        if cv2.contourArea(c) < MIN_AREA:
            continue
        name, corners, circ = classify(c)
        m = cv2.moments(c)
        cx = int(m["m10"] / m["m00"])
        cy = int(m["m01"] / m["m00"])
        results.append({"form": name, "hjørner": corners, "sirkularitet": round(circ, 2), "senter": (cx, cy)})

        cv2.drawContours(out, [c], -1, (0, 200, 0), 2)
        cv2.putText(out, name, (cx - 30, cy), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
    return out, mask, results

    

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--image", help="sti til bildefil")
    ap.add_argument("--demo", action="store_true", help="bruk syntetisk testbilde")
    ap.add_argument("--camera", action="store_true", help="ta bilde med Pi-kamera")
    ap.add_argument("--show", action="store_true", help="vis resultat i vindu")
    args = ap.parse_args()

    if args.demo:
        img = make_demo_image()
    elif args.camera:
        img = capture_from_pi_camera()
    elif args.image:
        img = cv2.imread(args.image)
        if img is None:
            raise SystemExit(f"Fant ikke bildet: {args.image}")
    else:
        raise SystemExit("Bruk --demo, --image <fil> eller --camera")

    cv2.imwrite("original.png", img)  # original i samme orientering som maske og resultat
    out, mask, results = detect(img)

    for r in results:
        print(f"{r['form']:8s} hjørner={r['hjørner']} sirkularitet={r['sirkularitet']} senter={r['senter']}")
    print(f"Fant {len(results)} objekt(er)")

    cv2.imwrite("resultat.png", out)
    cv2.imwrite("maske.png", mask)
    print("Lagret original.png, resultat.png og maske.png")

    if args.show:
        cv2.imshow("resultat", out)
        cv2.imshow("maske", mask)
        cv2.waitKey(0)
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()