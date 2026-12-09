"""Giao diện và xử lý sự kiện cho tab Hàng loạt."""

from pathlib import Path

import gradio as gr
from PIL import Image

from config import BATCH_TABLE_HEADERS, CONF_STEP, DEFAULT_CONF, MAX_CONF, MIN_CONF
from detector import predict_image
from stats import create_batch_chart, export_batch_csv, summarize_batch

SVG_FOLDER = (
    '<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<path d="M22 19a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h5l2 3h9a2 2 0 0 1 2 2z"/></svg>'
)
SVG_SLIDERS = (
    '<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<line x1="4" y1="21" x2="4" y2="14"/><line x1="4" y1="10" x2="4" y2="3"/>'
    '<line x1="12" y1="21" x2="12" y2="12"/><line x1="12" y1="8" x2="12" y2="3"/>'
    '<line x1="20" y1="21" x2="20" y2="16"/><line x1="20" y1="12" x2="20" y2="3"/>'
    '<line x1="1" y1="14" x2="7" y2="14"/><line x1="9" y1="8" x2="15" y2="8"/>'
    '<line x1="17" y1="16" x2="23" y2="16"/></svg>'
)
SVG_GALLERY = (
    '<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<rect x="3" y="3" width="18" height="18" rx="2"/><circle cx="8.5" cy="8.5" r="1.5"/>'
    '<polyline points="21 15 16 10 5 21"/></svg>'
)
SVG_CHART = (
    '<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<line x1="18" y1="20" x2="18" y2="10"/><line x1="12" y1="20" x2="12" y2="4"/>'
    '<line x1="6" y1="20" x2="6" y2="14"/></svg>'
)
SVG_ALERT = (
    '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/>'
    '<line x1="12" y1="16" x2="12.01" y2="16"/></svg>'
)


def _render_batch_summary_cards(summary: dict | None) -> str:
    """Tạo thẻ HTML tổng kết cho kết quả phân loại hàng loạt."""
    if not summary:
        return (
            '<div class="verdict-card verdict-empty">'
            f'<div class="verdict-icon">{SVG_FOLDER}</div>'
            "<div>"
            '<div class="verdict-badge">Sẵn sàng phân loại hàng loạt</div>'
            '<div class="verdict-desc">Tải lên nhiều ảnh trái cây ở phía trên rồi bấm "Phân loại hàng loạt".</div>'
            "</div>"
            "</div>"
        )

    return (
        '<div class="kpi-grid">'
        f'<div class="kpi-card"><div class="kpi-label">Tổng số ảnh</div><div class="kpi-value">{summary["total_images"]}</div></div>'
        f'<div class="kpi-card kpi-green"><div class="kpi-label">Số trái tươi</div><div class="kpi-value">{summary["total_fresh"]}</div></div>'
        f'<div class="kpi-card kpi-red"><div class="kpi-label">Số trái hỏng</div><div class="kpi-value">{summary["total_rotten"]}</div></div>'
        f'<div class="kpi-card kpi-green"><div class="kpi-label">Tỷ lệ tươi</div><div class="kpi-value">{summary["overall_fresh_rate"]:.1f}%</div></div>'
        f'<div class="kpi-card"><div class="kpi-label">Ảnh ĐẠT</div><div class="kpi-value">{summary["passed_images"]}/{summary["total_images"]} ({summary["passed_rate"]:.1f}%)</div></div>'
        "</div>"
    )


def handle_batch_predict(files: list[str] | None, conf: float):
    """Xử lý danh sách ảnh tải lên, tạo biểu đồ và xuất CSV."""
    empty_summary = summarize_batch([])
    if not files:
        notice_html = (
            '<div class="verdict-card verdict-empty">'
            f'<div class="verdict-icon">{SVG_ALERT}</div>'
            "<div>"
            '<div class="verdict-badge">Chưa có ảnh nào được chọn</div>'
            '<div class="verdict-desc">Vui lòng chọn ít nhất 1 ảnh trái cây trước khi bấm phân loại.</div>'
            "</div>"
            "</div>"
        )
        return (
            [],
            notice_html,
            create_batch_chart(0, 0),
            empty_summary["df"],
            gr.update(value=None, visible=False),
        )

    gallery_items = []
    batch_records = []

    for file_path in files:
        path = Path(file_path)
        with Image.open(path) as img:
            res = predict_image(img, conf)

        caption = f"{path.name} | {res['verdict']} (Tươi: {res['fresh_count']}, Hỏng: {res['rotten_count']})"
        gallery_items.append((res["annotated_image"], caption))
        batch_records.append({"filename": path.name, "result": res})

    summary = summarize_batch(batch_records)
    summary_html = _render_batch_summary_cards(summary)
    chart_fig = create_batch_chart(summary["total_fresh"], summary["total_rotten"])
    csv_path = export_batch_csv(summary["df"])

    return (
        gallery_items,
        summary_html,
        chart_fig,
        summary["df"],
        gr.update(value=csv_path, visible=True),
    )


def build_batch_tab() -> None:
    """Dựng giao diện tab Hàng loạt gồm thư viện ảnh, biểu đồ, bảng và nút tải CSV."""
    with gr.Tab("Hàng loạt"):
        with gr.Row(equal_height=False):
            with gr.Column(scale=7, elem_classes=["soft-panel"]):
                gr.HTML(
                    '<div class="panel-heading">'
                    f'<span class="panel-heading-title">{SVG_FOLDER} Danh sách ảnh kiểm tra theo lô</span>'
                    '<span class="panel-heading-hint">Chọn nhiều ảnh cùng lúc</span>'
                    "</div>"
                )
                batch_input = gr.File(
                    file_count="multiple",
                    file_types=["image"],
                    label="Tải lên nhiều ảnh trái cây",
                )
            with gr.Column(scale=5, elem_classes=["soft-panel"]):
                gr.HTML(
                    '<div class="panel-heading">'
                    f'<span class="panel-heading-title">{SVG_SLIDERS} Thiết lập &amp; Xuất báo cáo</span>'
                    '<span class="panel-heading-hint">CSV hỗ trợ Excel tiếng Việt</span>'
                    "</div>"
                )
                conf_slider = gr.Slider(
                    minimum=MIN_CONF,
                    maximum=MAX_CONF,
                    value=DEFAULT_CONF,
                    step=CONF_STEP,
                    label="Ngưỡng tin cậy (Confidence)",
                )
                batch_btn = gr.Button("Phân loại hàng loạt", variant="primary", size="lg")
                download_csv = gr.DownloadButton(
                    label="Tải kết quả CSV (Excel)",
                    visible=False,
                )

        batch_summary = gr.HTML(value=_render_batch_summary_cards(None))

        with gr.Row(equal_height=False):
            with gr.Column(scale=7, elem_classes=["soft-panel"]):
                gr.HTML(value=f'<div class="section-title">{SVG_GALLERY} Thư viện ảnh kết quả</div>')
                batch_gallery = gr.Gallery(
                    label="Thư viện ảnh kết quả",
                    show_label=False,
                    columns=3,
                    height=360,
                    object_fit="contain",
                )
            with gr.Column(scale=5, elem_classes=["soft-panel"]):
                gr.HTML(value=f'<div class="section-title">{SVG_CHART} Biểu đồ tỷ lệ Tươi / Hỏng</div>')
                batch_chart = gr.Plot(
                    value=create_batch_chart(0, 0),
                    label="Biểu đồ tỷ lệ Tươi / Hỏng",
                    show_label=False,
                )

        with gr.Column(elem_classes=["soft-panel"]):
            batch_table = gr.Dataframe(
                headers=BATCH_TABLE_HEADERS,
                datatype=["str", "number", "number", "number", "number", "str", "number"],
                interactive=False,
                label="Bảng kết quả chi tiết theo từng ảnh",
            )

        batch_btn.click(
            fn=handle_batch_predict,
            inputs=[batch_input, conf_slider],
            outputs=[batch_gallery, batch_summary, batch_chart, batch_table, download_csv],
        )
