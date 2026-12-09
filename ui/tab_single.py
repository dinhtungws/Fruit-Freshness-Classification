"""Giao diện và xử lý sự kiện cho tab Một ảnh."""

import gradio as gr
from PIL import Image

from config import CONF_STEP, DEFAULT_CONF, MAX_CONF, MIN_CONF, SINGLE_TABLE_HEADERS
from detector import predict_image
from stats import build_single_table

SVG_UPLOAD = (
    '<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="17 8 12 3 7 8"/>'
    '<line x1="12" y1="3" x2="12" y2="15"/></svg>'
)
SVG_IMAGE = (
    '<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<rect x="3" y="3" width="18" height="18" rx="2"/><circle cx="8.5" cy="8.5" r="1.5"/>'
    '<polyline points="21 15 16 10 5 21"/></svg>'
)
SVG_CHECK = (
    '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<polyline points="20 6 9 17 4 12"/></svg>'
)
SVG_X = (
    '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/></svg>'
)
SVG_INFO = (
    '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<circle cx="12" cy="12" r="10"/><line x1="12" y1="16" x2="12" y2="12"/>'
    '<line x1="12" y1="8" x2="12.01" y2="8"/></svg>'
)
SVG_CAMERA = (
    '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<path d="M23 19a2 2 0 0 1-2 2H3a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h4l2-3h6l2 3h4a2 2 0 0 1 2 2z"/>'
    '<circle cx="12" cy="13" r="4"/></svg>'
)
SVG_BULB = (
    '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<path d="M9 18h6"/><path d="M10 22h4"/>'
    '<path d="M12 2a7 7 0 0 0-4 12.7V17h8v-2.3A7 7 0 0 0 12 2z"/></svg>'
)


def _render_verdict_card(verdict: str, fresh_count: int, rotten_count: int) -> str:
    """Tạo thẻ HTML hiển thị kết luận chất lượng theo trạng thái."""
    if verdict == "ĐẠT":
        return (
            '<div class="verdict-card verdict-pass">'
            f'<div class="verdict-icon">{SVG_CHECK}</div>'
            "<div>"
            '<div class="verdict-badge">ĐẠT – Tất cả trái còn tươi</div>'
            f'<div class="verdict-desc">Phát hiện {fresh_count} trái tươi, không có trái hỏng · Đủ điều kiện đóng gói.</div>'
            "</div>"
            "</div>"
        )
    if verdict == "KHÔNG ĐẠT":
        return (
            '<div class="verdict-card verdict-fail">'
            f'<div class="verdict-icon">{SVG_X}</div>'
            "<div>"
            '<div class="verdict-badge">KHÔNG ĐẠT – Có trái hỏng, cần loại bỏ</div>'
            f'<div class="verdict-desc">Phát hiện {rotten_count} trái hỏng và {fresh_count} trái tươi · Cần tách loại trái hỏng.</div>'
            "</div>"
            "</div>"
        )
    if verdict == "CHƯA PHÁT HIỆN":
        return (
            '<div class="verdict-card verdict-empty">'
            f'<div class="verdict-icon">{SVG_INFO}</div>'
            "<div>"
            '<div class="verdict-badge">Không phát hiện được trái cây</div>'
            '<div class="verdict-desc">Hãy thử giảm ngưỡng tin cậy xuống 0.15–0.20 hoặc chọn ảnh rõ nét hơn.</div>'
            "</div>"
            "</div>"
        )
    return (
        '<div class="verdict-card verdict-empty">'
        f'<div class="verdict-icon">{SVG_CAMERA}</div>'
        "<div>"
        '<div class="verdict-badge">Chưa có ảnh kiểm tra</div>'
        '<div class="verdict-desc">Vui lòng tải lên 1 ảnh trái cây ở cột bên trái rồi bấm "Phân loại".</div>'
        "</div>"
        "</div>"
    )


def _render_kpi_cards(
    total: int = 0,
    fresh_count: int = 0,
    rotten_count: int = 0,
    avg_conf: float = 0.0,
    elapsed_ms: float = 0.0,
) -> str:
    """Tạo hàng thẻ số liệu cho tab Một ảnh."""
    avg_text = f"{avg_conf * 100:.1f}%" if total > 0 else "—"
    time_text = f"{elapsed_ms:.1f} ms" if elapsed_ms > 0 else "0.0 ms"
    return (
        '<div class="kpi-grid">'
        f'<div class="kpi-card"><div class="kpi-label">Số trái phát hiện</div><div class="kpi-value">{total}</div></div>'
        f'<div class="kpi-card kpi-green"><div class="kpi-label">Số trái tươi</div><div class="kpi-value">{fresh_count}</div></div>'
        f'<div class="kpi-card kpi-red"><div class="kpi-label">Số trái hỏng</div><div class="kpi-value">{rotten_count}</div></div>'
        f'<div class="kpi-card"><div class="kpi-label">Độ tin cậy TB</div><div class="kpi-value">{avg_text}</div></div>'
        f'<div class="kpi-card"><div class="kpi-label">Thời gian xử lý</div><div class="kpi-value">{time_text}</div></div>'
        "</div>"
    )


def handle_single_predict(image: Image.Image | None, conf: float):
    """Xử lý dự đoán một ảnh khi người dùng bấm nút Phân loại."""
    if image is None:
        return (
            None,
            _render_verdict_card("NO_IMAGE", 0, 0),
            _render_kpi_cards(),
            build_single_table([]),
        )

    res = predict_image(image, conf)
    verdict_html = _render_verdict_card(res["verdict"], res["fresh_count"], res["rotten_count"])
    kpi_html = _render_kpi_cards(
        total=res["total"],
        fresh_count=res["fresh_count"],
        rotten_count=res["rotten_count"],
        avg_conf=res["avg_confidence"],
        elapsed_ms=res["elapsed_ms"],
    )
    df = build_single_table(res["detections"])
    return res["annotated_image"], verdict_html, kpi_html, df


def build_single_tab() -> None:
    """Dựng giao diện tab Một ảnh với bố cục 2 cột hiện đại."""
    with gr.Tab("Một ảnh"):
        with gr.Row(equal_height=False):
            with gr.Column(scale=5, elem_classes=["soft-panel"]):
                gr.HTML(
                    '<div class="panel-heading">'
                    f'<span class="panel-heading-title">{SVG_UPLOAD} 1. Ảnh đầu vào &amp; Ngưỡng</span>'
                    '<span class="panel-heading-hint">JPG · PNG · WEBP</span>'
                    "</div>"
                )
                single_input = gr.Image(
                    type="pil",
                    label="Tải lên ảnh trái cây",
                    height=330,
                )
                conf_slider = gr.Slider(
                    minimum=MIN_CONF,
                    maximum=MAX_CONF,
                    value=DEFAULT_CONF,
                    step=CONF_STEP,
                    label="Ngưỡng tin cậy (Confidence)",
                )
                single_btn = gr.Button("Phân loại", variant="primary", size="lg")
                gr.HTML(
                    f'<div class="tip-box">{SVG_BULB}'
                    "<span><strong>Mẹo chụp ảnh:</strong> Chọn ảnh đủ sáng, trái cây nằm rõ trong khung hình để hệ thống nhận diện chính xác hơn.</span>"
                    "</div>"
                )

            with gr.Column(scale=7, elem_classes=["soft-panel"]):
                gr.HTML(
                    '<div class="panel-heading">'
                    f'<span class="panel-heading-title">{SVG_IMAGE} 2. Kết quả nhận diện &amp; Đánh giá</span>'
                    '<span class="panel-heading-hint">Xanh: Tươi · Đỏ: Hỏng</span>'
                    "</div>"
                )
                single_output = gr.Image(
                    type="pil",
                    label="Ảnh kết quả phát hiện",
                    height=330,
                )
                verdict_html = gr.HTML(value=_render_verdict_card("NO_IMAGE", 0, 0))
                kpi_html = gr.HTML(value=_render_kpi_cards())

        with gr.Column(elem_classes=["soft-panel"]):
            single_table = gr.Dataframe(
                headers=SINGLE_TABLE_HEADERS,
                datatype=["str", "str", "str"],
                interactive=False,
                label="Bảng chi tiết các đối tượng phát hiện",
            )

        single_btn.click(
            fn=handle_single_predict,
            inputs=[single_input, conf_slider],
            outputs=[single_output, verdict_html, kpi_html, single_table],
        )
