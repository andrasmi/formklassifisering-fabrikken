from pathlib import Path

from ultralytics import YOLO


def main():
    vekter = sorted(Path("runs").rglob("best.pt"), key=lambda p: p.stat().st_mtime)
    if not vekter:
        raise SystemExit("Fant ingen best.pt under runs/")
    best = vekter[-1]
    print("Bruker:", best)

    # Sjekk hvilket datasett denne modellen ble trent på
    args = best.parent.parent / "args.yaml"
    if args.exists():
        for linje in args.read_text().splitlines():
            if linje.startswith("data:"):
                print("Trent på:", linje)

    model = YOLO(str(best))

    m = model.val(data="split_scenario/data.yaml", split="test",
                  imgsz=512, plots=True, workers=0)

    print(f"\nTotalt: precision={m.box.mp:.3f} recall={m.box.mr:.3f} "
          f"mAP50={m.box.map50:.3f} mAP50-95={m.box.map:.3f}")
    for i, klasse in enumerate(m.box.ap_class_index):
        p, r, ap50, ap = m.box.class_result(i)
        print(f"{m.names[int(klasse)]:10s} precision={p:.3f} recall={r:.3f} mAP50={ap50:.3f}")

    model.predict(source="split_scenario/test/images", save=True,
                  conf=0.25, imgsz=512)


if __name__ == "__main__":
    main()