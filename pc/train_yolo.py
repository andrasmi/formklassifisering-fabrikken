from ultralytics import YOLO

def main():

    # Last ned YOLO11 Nano automatisk første gang
    model = YOLO("yolo11n.pt")

    results = model.train(
        data="split_scenario/data.yaml",
        epochs=50,
        imgsz=512,
        batch=16,
        device=0,
        project="shape_project",
        name="shape_yolo_scenario"
    )

    print(results)

if __name__ == "__main__":
    main()
