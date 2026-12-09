"""Nạp mô hình YOLO11n một lần và thực hiện suy luận trả về dữ liệu có cấu trúc."""

import time

from PIL import Image, ImageOps
from ultralytics import YOLO

from config import CLASS_STATUS_VI, DEFAULT_CONF, MODEL_PATH, ROTTEN_CLASSES
from drawing import draw_detections

if not MODEL_PATH.exists():
    raise FileNotFoundError(
        f"Không tìm thấy file mô hình tại: {MODEL_PATH}. "
        "Vui lòng đặt best.pt cùng thư mục với app.py."
    )

# Nạp mô hình một lần khi import module (chạy trên CPU)
MODEL = YOLO(str(MODEL_PATH))


def is_rotten_class(class_name: str) -> bool:
    """Xác định lớp phát hiện có phải trạng thái hỏng hay không."""
    return class_name.strip().lower() in ROTTEN_CLASSES


def format_fruit_label(class_name: str) -> str:
    """Hiển thị tên lớp rõ ràng cho bảng chi tiết."""
    return f"Trái cây ({class_name})"


def warmup_model() -> None:
    """Làm nóng mô hình trên CPU để lần dự đoán đầu tiên phản hồi nhanh."""
    MODEL.predict(
        source=Image.new("RGB", (640, 640), (255, 255, 255)),
        conf=DEFAULT_CONF,
        device="cpu",
        verbose=False,
    )


def predict_image(image: Image.Image, conf: float = DEFAULT_CONF) -> dict:
    """Chạy suy luận trên một ảnh PIL và trả về kết quả đã tổng hợp."""
    rgb_image = ImageOps.exif_transpose(image).convert("RGB")

    start = time.perf_counter()
    results = MODEL.predict(source=rgb_image, conf=float(conf), device="cpu", verbose=False)
    elapsed_ms = (time.perf_counter() - start) * 1000.0

    result = results[0]
    detections: list[dict] = []
    fresh_count = 0
    rotten_count = 0

    boxes = result.boxes
    if boxes is not None and len(boxes) > 0:
        for box in boxes:
            cls_id = int(box.cls[0].item())
            score = float(box.conf[0].item())
            bbox = box.xyxy[0].tolist()
            raw_name = str(MODEL.names.get(cls_id, cls_id))
            rotten = is_rotten_class(raw_name)

            if rotten:
                rotten_count += 1
            else:
                fresh_count += 1

            status = CLASS_STATUS_VI.get(
                raw_name.strip().lower(),
                "Hỏng" if rotten else "Tươi",
            )

            detections.append(
                {
                    "bbox": bbox,
                    "raw_name": raw_name,
                    "label": format_fruit_label(raw_name),
                    "is_rotten": rotten,
                    "status": status,
                    "confidence": score,
                }
            )

    total = fresh_count + rotten_count
    if total == 0:
        verdict = "CHƯA PHÁT HIỆN"
    elif rotten_count > 0:
        verdict = "KHÔNG ĐẠT"
    else:
        verdict = "ĐẠT"

    avg_confidence = (
        sum(item["confidence"] for item in detections) / total if total > 0 else 0.0
    )
    annotated_image = draw_detections(rgb_image, detections)

    return {
        "annotated_image": annotated_image,
        "detections": detections,
        "fresh_count": fresh_count,
        "rotten_count": rotten_count,
        "total": total,
        "avg_confidence": avg_confidence,
        "verdict": verdict,
        "elapsed_ms": elapsed_ms,
    }
