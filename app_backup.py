"""Ứng dụng demo phân loại độ tươi trái cây sau thu hoạch bằng YOLO11n và Gradio."""

from pathlib import Path
import tempfile
import time

import gradio as gr
import pandas as pd
from PIL import Image, ImageOps
from ultralytics import YOLO

# Đường dẫn tuyệt đối tới thư mục chứa app.py và file trọng số best.pt
BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "best.pt"

if not MODEL_PATH.exists():
    raise FileNotFoundError(
        f"Không tìm thấy file mô hình tại: {MODEL_PATH}. "
        "Vui lòng đặt best.pt cùng thư mục với app.py."
    )

# Nạp mô hình YOLO11n một lần khi khởi động (chạy trên CPU)
MODEL = YOLO(str(MODEL_PATH))

# Tập tên lớp biểu thị trạng thái hỏng dựa trên model.names thực tế: {0: 'fresh', 1: 'rotten'}
ROTTEN_CLASSES = {"rotten"}

COT_CHI_TIET_ANH = ["Loại", "Tình trạng", "Độ tin cậy"]
COT_HANG_LOAT = [
    "Tên ảnh",
    "Số trái tươi",
    "Số trái hỏng",
    "Tổng phát hiện",
    "Tỷ lệ tươi (%)",
    "Kết luận",
    "Thời gian (ms)",
]


def is_rotten_class(class_name: str) -> bool:
    """Xác định lớp phát hiện có phải trạng thái hỏng hay không."""
    return class_name.strip().lower() in ROTTEN_CLASSES


def format_fruit_label(class_name: str) -> str:
    """Hiển thị tên lớp rõ ràng cho bảng chi tiết."""
    return f"Trái cây ({class_name})"


def analyze_single_pil(image: Image.Image, conf: float) -> dict:
    """Chạy suy luận YOLO11n trên một ảnh PIL và trả về kết quả đã tổng hợp."""
    rgb_image = ImageOps.exif_transpose(image).convert("RGB")

    start = time.perf_counter()
    results = MODEL.predict(source=rgb_image, conf=float(conf), device="cpu", verbose=False)
    elapsed_ms = (time.perf_counter() - start) * 1000.0

    result = results[0]
    # result.plot() trả về mảng BGR nên cần đảo kênh sang RGB cho PIL
    annotated_rgb = result.plot()[:, :, ::-1]
    annotated_pil = Image.fromarray(annotated_rgb)

    rows = []
    fresh_count = 0
    rotten_count = 0

    boxes = result.boxes
    if boxes is not None and len(boxes) > 0:
        for box in boxes:
            cls_id = int(box.cls[0].item())
            score = float(box.conf[0].item())
            raw_name = str(MODEL.names.get(cls_id, cls_id))

            if is_rotten_class(raw_name):
                rotten_count += 1
                status = "Hỏng"
            else:
                fresh_count += 1
                status = "Tươi"

            rows.append(
                {
                    "Loại": format_fruit_label(raw_name),
                    "Tình trạng": status,
                    "Độ tin cậy": f"{score * 100:.1f}%",
                }
            )

    total = fresh_count + rotten_count
    if total == 0:
        verdict = "CHƯA PHÁT HIỆN"
    elif rotten_count > 0:
        verdict = "KHÔNG ĐẠT"
    else:
        verdict = "ĐẠT"

    return {
        "annotated_image": annotated_pil,
        "rows": rows,
        "fresh_count": fresh_count,
        "rotten_count": rotten_count,
        "total": total,
        "verdict": verdict,
        "elapsed_ms": elapsed_ms,
    }


def predict_single(image: Image.Image | None, conf: float):
    """Xử lý tab Một ảnh."""
    empty_df = pd.DataFrame(columns=COT_CHI_TIET_ANH)
    if image is None:
        return None, "Vui lòng tải lên 1 ảnh để kiểm tra.", empty_df, "0.0 ms"

    res = analyze_single_pil(image, conf)
    if res["verdict"] == "ĐẠT":
        verdict_text = f"ĐẠT — Tất cả {res['fresh_count']} trái đều còn tươi."
    elif res["verdict"] == "KHÔNG ĐẠT":
        verdict_text = (
            f"KHÔNG ĐẠT — Phát hiện {res['rotten_count']} trái hỏng "
            f"(và {res['fresh_count']} trái tươi)."
        )
    else:
        verdict_text = "CHƯA PHÁT HIỆN — Không tìm thấy trái cây ở ngưỡng tin cậy hiện tại."

    df = pd.DataFrame(res["rows"], columns=COT_CHI_TIET_ANH)
    return res["annotated_image"], verdict_text, df, f"{res['elapsed_ms']:.1f} ms"


def predict_batch(files: list[str] | None, conf: float):
    """Xử lý tab Hàng loạt và tạo file CSV utf-8-sig."""
    empty_df = pd.DataFrame(columns=COT_HANG_LOAT)
    if not files:
        return [], empty_df, "Chưa có ảnh nào được tải lên.", gr.update(value=None, visible=False)

    gallery_items = []
    summary_rows = []
    total_fresh = 0
    total_rotten = 0
    passed_images = 0

    for file_path in files:
        path = Path(file_path)
        with Image.open(path) as img:
            res = analyze_single_pil(img, conf)

        total_fresh += res["fresh_count"]
        total_rotten += res["rotten_count"]
        if res["verdict"] == "ĐẠT":
            passed_images += 1

        fresh_rate = (res["fresh_count"] / res["total"] * 100.0) if res["total"] > 0 else 0.0
        caption = f"{path.name} | {res['verdict']} (Tươi: {res['fresh_count']}, Hỏng: {res['rotten_count']})"
        gallery_items.append((res["annotated_image"], caption))

        summary_rows.append(
            {
                "Tên ảnh": path.name,
                "Số trái tươi": res["fresh_count"],
                "Số trái hỏng": res["rotten_count"],
                "Tổng phát hiện": res["total"],
                "Tỷ lệ tươi (%)": round(fresh_rate, 1),
                "Kết luận": res["verdict"],
                "Thời gian (ms)": round(res["elapsed_ms"], 1),
            }
        )

    df = pd.DataFrame(summary_rows, columns=COT_HANG_LOAT)

    total_fruits = total_fresh + total_rotten
    overall_fresh_rate = (total_fresh / total_fruits * 100.0) if total_fruits > 0 else 0.0
    passed_rate = (passed_images / len(files) * 100.0) if files else 0.0

    summary_text = (
        f"Đã xử lý **{len(files)}** ảnh | "
        f"Tổng phát hiện: **{total_fruits}** trái (**{total_fresh}** tươi, **{total_rotten}** hỏng) | "
        f"Tỷ lệ tươi: **{overall_fresh_rate:.1f}%** | "
        f"Ảnh ĐẠT: **{passed_images}/{len(files)} ({passed_rate:.1f}%)**"
    )

    # Xuất CSV dùng utf-8-sig để Excel hiển thị đúng tiếng Việt
    csv_path = Path(tempfile.gettempdir()) / "ket_qua_phan_loai_trai_cay.csv"
    df.to_csv(csv_path, index=False, encoding="utf-8-sig")

    return gallery_items, df, summary_text, gr.update(value=str(csv_path), visible=True)


def build_app() -> gr.Blocks:
    """Khởi tạo giao diện Gradio gồm 2 tab: Một ảnh và Hàng loạt."""
    with gr.Blocks(title="Phân loại độ tươi của trái cây") as demo:
        gr.Markdown(
            "# Phân loại độ tươi của trái cây\n"
            "Phục vụ phân loại chất lượng sau thu hoạch · YOLO11n"
        )

        conf_slider = gr.Slider(
            minimum=0.05,
            maximum=0.95,
            value=0.25,
            step=0.05,
            label="Ngưỡng tin cậy (Confidence)",
        )

        with gr.Tabs():
            with gr.Tab("Một ảnh"):
                with gr.Row():
                    single_input = gr.Image(type="pil", label="Tải lên ảnh trái cây")
                    single_output = gr.Image(type="pil", label="Ảnh kết quả phát hiện")

                single_btn = gr.Button("Phân loại ảnh", variant="primary")

                with gr.Row():
                    verdict_box = gr.Textbox(label="Kết luận chất lượng", interactive=False)
                    time_box = gr.Textbox(label="Thời gian xử lý", interactive=False)

                single_table = gr.Dataframe(
                    headers=COT_CHI_TIET_ANH,
                    datatype=["str", "str", "str"],
                    interactive=False,
                    label="Bảng chi tiết phát hiện",
                )

                single_btn.click(
                    fn=predict_single,
                    inputs=[single_input, conf_slider],
                    outputs=[single_output, verdict_box, single_table, time_box],
                )

            with gr.Tab("Hàng loạt"):
                batch_input = gr.File(
                    file_count="multiple",
                    file_types=["image"],
                    label="Tải lên nhiều ảnh trái cây",
                )
                batch_btn = gr.Button("Phân loại hàng loạt", variant="primary")
                batch_summary = gr.Markdown("Tải nhiều ảnh lên rồi bấm **Phân loại hàng loạt**.")

                batch_gallery = gr.Gallery(
                    label="Thư viện ảnh kết quả",
                    columns=3,
                    height="auto",
                    object_fit="contain",
                )
                batch_table = gr.Dataframe(
                    headers=COT_HANG_LOAT,
                    datatype=["str", "number", "number", "number", "number", "str", "number"],
                    interactive=False,
                    label="Bảng kết quả hàng loạt",
                )
                download_csv = gr.DownloadButton(
                    label="Tải kết quả CSV",
                    visible=False,
                )

                batch_btn.click(
                    fn=predict_batch,
                    inputs=[batch_input, conf_slider],
                    outputs=[batch_gallery, batch_table, batch_summary, download_csv],
                )

    return demo


demo = build_app()

if __name__ == "__main__":
    # Làm nóng mô hình trên CPU để lần dự đoán đầu tiên trên giao diện phản hồi nhanh
    MODEL.predict(
        source=Image.new("RGB", (640, 640), (255, 255, 255)),
        conf=0.25,
        device="cpu",
        verbose=False,
    )
    demo.launch(
        server_name="127.0.0.1",
        server_port=7860,
        theme=gr.themes.Soft(),
    )
