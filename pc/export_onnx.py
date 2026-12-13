from ultralytics import YOLO


def main():
    model = YOLO(r"runs/detect/shape_project/shape_yolo_scenario/weights/best.pt")
    model.export(format="onnx", imgsz=512, opset=12, simplify=False)


if __name__ == "__main__":
    main()