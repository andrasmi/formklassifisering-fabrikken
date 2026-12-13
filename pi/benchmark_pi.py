#!/usr/bin/env python3
"""Sammenligner OpenCV-formdeteksjon og YOLO på de samme bildene.
Måler tid per bilde og hvor mange som blir riktig (fasit hentes fra filnavnet).

  python3 benchmark_pi.py testsett --onnx best.onnx
  python3 benchmark_pi.py testsett --onnx best.onnx --ingen-crop
  python3 benchmark_pi.py testsett --pt best.pt      # hvis ultralytics er installert
"""
import argparse
import glob
import time
from collections import defaultdict
from pathlib import Path

import cv2
import numpy as np

import shape_detection

KLASSER = ["firkant", "sirkel", "trekant"]  # samme rekkefølge som i data.yaml
CONF = 0.25
IMGSZ = 512
SCENARIOER = ["kamera_venstre", "kamera_hoyre", "kamera_rotasjon",
              "redusert_lys", "skygge", "normal"]


def fasit(navn):
    for k in KLASSER:
        if k in navn:
            return k
    return None


def scenario(navn):
    for s in SCENARIOER:
        if s in navn:
            return s
    return "ukjent"


class OnnxYolo:
    def __init__(self, sti):
        self.net = cv2.dnn.readNetFromONNX(sti)

    def __call__(self, img):
        h, w = img.shape[:2]
        blob = cv2.dnn.blobFromImage(img, 1 / 255.0, (IMGSZ, IMGSZ), swapRB=True, crop=False)
        self.net.setInput(blob)
        ut = np.squeeze(self.net.forward())
        if ut.shape[0] < ut.shape[1]:
            ut = ut.T                      # (antall_forslag, 4 + klasser)
        score = ut[:, 4:]
        kl = score.argmax(1)
        conf = score.max(1)
        m = conf > CONF
        if not m.any():
            return []
        b, kl, conf = ut[m, :4], kl[m], conf[m]
        sx, sy = w / IMGSZ, h / IMGSZ
        boks = [[int((cx - bw / 2) * sx), int((cy - bh / 2) * sy), int(bw * sx), int(bh * sy)]
                for cx, cy, bw, bh in b]
        idx = np.array(cv2.dnn.NMSBoxes(boks, conf.tolist(), CONF, 0.45)).flatten()
        return [(KLASSER[int(kl[i])], float(conf[i])) for i in idx]


class UltraYolo:
    def __init__(self, sti):
        from ultralytics import YOLO
        self.m = YOLO(sti)

    def __call__(self, img):
        r = self.m.predict(img, imgsz=IMGSZ, conf=CONF, verbose=False)[0]
        return [(r.names[int(b.cls)].lower(), float(b.conf)) for b in r.boxes]


def opencv_metode(img):
    _, _, res = shape_detection.detect(img)
    return [(r["form"], 0.0) for r in res]


def kjor(tittel, metode, data):
    for _, img, _ in data[:3]:      # oppvarming, telles ikke med
        metode(img)
    tider, riktig, ekstra, feil = [], 0, 0, []
    per = defaultdict(lambda: [0, 0])
    for fil, img, sann in data:
        t0 = time.perf_counter()
        funn = metode(img)
        tider.append((time.perf_counter() - t0) * 1000)
        former = [f for f, _ in funn]
        ok = sann in former
        riktig += ok
        ekstra += len(former) - (1 if ok else 0)
        per[scenario(fil.name)][0] += ok
        per[scenario(fil.name)][1] += 1
        if not ok:
            feil.append(f"{fil.name.split('.rf.')[0]} -> {former or 'ingenting'}")
    n = len(data)
    print(f"\n=== {tittel} ===")
    print(f"riktig: {riktig}/{n}   ekstra objekter totalt: {ekstra}")
    print(f"tid per bilde: snitt {np.mean(tider):.1f} ms, median {np.median(tider):.1f} ms, "
          f"maks {np.max(tider):.1f} ms  (ca. {1000 / np.mean(tider):.1f} bilder/s)")
    for s, (a, b) in sorted(per.items()):
        print(f"  {s:16s} {a}/{b}")
    for f in feil[:10]:
        print("  feil:", f)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mappe", help="mappe med testbilder")
    ap.add_argument("--onnx", help="sti til best.onnx")
    ap.add_argument("--pt", help="sti til best.pt (krever ultralytics)")
    ap.add_argument("--ingen-crop", action="store_true",
                    help="OpenCV analyserer hele bildet i stedet for CROP-utsnittet")
    args = ap.parse_args()

    if args.ingen_crop:
        shape_detection.CROP = None

    data = []
    for f in sorted(glob.glob(str(Path(args.mappe) / "*"))):
        if not f.lower().endswith((".jpg", ".jpeg", ".png")):
            continue
        img = cv2.imread(f)
        sann = fasit(Path(f).name)
        if img is not None and sann:
            data.append((Path(f), img, sann))
    if not data:
        raise SystemExit("Fant ingen bilder")
    print(f"{len(data)} bilder, OpenCV {cv2.__version__}")

    kjor("OpenCV (shape_detection.py)", opencv_metode, data)
    if args.onnx:
        kjor("YOLO (ONNX via OpenCV dnn)", OnnxYolo(args.onnx), data)
    if args.pt:
        kjor("YOLO (ultralytics)", UltraYolo(args.pt), data)


if __name__ == "__main__":
    main()