"""Giao diện và xử lý sự kiện cho tab Trợ lý AI & Khảo sát thị trường và bong bóng chat hình lá cây."""

import gradio as gr

from chatbot import (
    WELCOME_MESSAGE,
    create_survey_chart,
    load_survey_df,
    process_chat_message,
    start_survey,
    summarize_survey,
)
from config import SURVEY_CSV_PATH, SURVEY_HEADERS

SVG_LEAF = (
    '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<path d="M11 20A7 7 0 0 1 9.8 6.1C15.5 5 17 4.48 19 2c1 2 2 4.18 2 8 0 5.5-4.78 10-10 10Z"/>'
    '<path d="M2 21c0-3 1.85-5.36 5.08-6C9.5 14.52 12 13 13 12"/></svg>'
)
SVG_CHAT = (
    '<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/></svg>'
)
SVG_CHART = (
    '<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<line x1="18" y1="20" x2="18" y2="10"/><line x1="12" y1="20" x2="12" y2="4"/>'
    '<line x1="6" y1="20" x2="6" y2="14"/></svg>'
)
SVG_CLOSE = (
    '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/></svg>'
)

LEAF_FAB_HTML = """
<button type="button" class="leaf-fab" data-toggle-leaf-chat="toggle" aria-label="Mở trợ lý AI và khảo sát">
  <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
    <path d="M11 20A7 7 0 0 1 9.8 6.1C15.5 5 17 4.48 19 2c1 2 2 4.18 2 8 0 5.5-4.78 10-10 10Z"/>
    <path d="M2 21c0-3 1.85-5.36 5.08-6C9.5 14.52 12 13 13 12"/>
  </svg>
  <span class="leaf-fab-tooltip">Hỏi đáp &amp; Khảo sát thị trường</span>
</button>
"""

LEAF_POPUP_HEADER_HTML = f"""
<div class="leaf-popup-header">
  <div class="leaf-popup-title">
    <span class="leaf-popup-icon">{SVG_LEAF}</span>
    <div>
      <div class="leaf-popup-name">Trợ lý AgroFresh AI</div>
      <div class="leaf-popup-status">Hỏi đáp · Tư vấn · Khảo sát</div>
    </div>
  </div>
  <button type="button" class="leaf-popup-close" data-toggle-leaf-chat="close" aria-label="Đóng khung chat">{SVG_CLOSE}</button>
</div>
"""


def _render_survey_kpis(summary: dict) -> str:
    """Tạo hàng thẻ KPI cho bảng thống kê khảo sát thị trường."""
    avg_text = f"{summary['avg_readiness']:.1f}/5" if summary["total"] > 0 else "—"
    return (
        '<div class="kpi-grid">'
        f'<div class="kpi-card kpi-green"><div class="kpi-label">Tổng phiếu</div><div class="kpi-value">{summary["total"]}</div></div>'
        f'<div class="kpi-card"><div class="kpi-label">Sẵn sàng TB</div><div class="kpi-value">{avg_text}</div></div>'
        f'<div class="kpi-card"><div class="kpi-label">Quan tâm nhiều</div><div class="kpi-value" style="font-size:0.95rem;">{summary["top_fruit"]}</div></div>'
        "</div>"
    )


def _refresh_dashboard():
    """Tải lại toàn bộ bảng, KPI, biểu đồ và nút tải CSV khảo sát."""
    df = load_survey_df()
    summary = summarize_survey(df)
    kpi_html = _render_survey_kpis(summary)
    chart = create_survey_chart(df)
    csv_update = (
        gr.update(value=str(SURVEY_CSV_PATH), visible=True)
        if len(df) > 0 and SURVEY_CSV_PATH.exists()
        else gr.update(value=None, visible=False)
    )
    return kpi_html, chart, df, csv_update


def handle_send(user_msg: str, history: list[dict], state: dict):
    """Xử lý gửi tin nhắn trong chatbot và cập nhật dashboard khảo sát."""
    new_history, new_state = process_chat_message(user_msg, history, state)
    kpi_html, chart, df, csv_update = _refresh_dashboard()
    return "", new_history, new_state, kpi_html, chart, df, csv_update


def handle_quick_prompt(prompt_text: str, history: list[dict], state: dict):
    """Xử lý khi người dùng bấm nút gợi ý câu hỏi nhanh."""
    new_history, new_state = process_chat_message(prompt_text, history, state)
    kpi_html, chart, df, csv_update = _refresh_dashboard()
    return new_history, new_state, kpi_html, chart, df, csv_update


def handle_start_survey(history: list[dict], state: dict):
    """Bắt đầu quy trình 5 câu hỏi khảo sát thị trường."""
    new_history, new_state = start_survey(history, state)
    return new_history, new_state


def handle_reset_chat():
    """Làm mới cuộc trò chuyện chatbot."""
    return [{"role": "assistant", "content": WELCOME_MESSAGE}], {"active": False, "step": 0, "answers": {}}


def build_chatbot_tab() -> tuple:
    """Dựng giao diện tab Trợ lý & Khảo sát thị trường và trả về các component thống kê."""
    init_df = load_survey_df()
    init_summary = summarize_survey(init_df)
    init_has_csv = len(init_df) > 0 and SURVEY_CSV_PATH.exists()

    with gr.Tab("Trợ lý & Khảo sát"):
        survey_state = gr.State({"active": False, "step": 0, "answers": {}})

        with gr.Row(equal_height=False):
            with gr.Column(scale=7, elem_classes=["soft-panel"]):
                gr.HTML(
                    '<div class="panel-heading">'
                    f'<span class="panel-heading-title">{SVG_CHAT} Trợ lý AI Tư vấn &amp; Khảo sát thị trường</span>'
                    '<span class="panel-heading-hint">Hỏi đáp 24/7 · Lưu khảo sát tự động</span>'
                    "</div>"
                )
                chatbot_ui = gr.Chatbot(
                    value=[{"role": "assistant", "content": WELCOME_MESSAGE}],
                    height=390,
                    layout="bubble",
                    show_label=False,
                )

                with gr.Row():
                    survey_btn = gr.Button("Bắt đầu khảo sát thị trường", variant="primary", scale=2)
                    q1_btn = gr.Button("Bảo quản trái cây", scale=1)
                    q2_btn = gr.Button("Hướng dẫn web", scale=1)
                    q3_btn = gr.Button("Ngưỡng 0.25", scale=1)

                with gr.Row():
                    msg_box = gr.Textbox(
                        placeholder="Nhập câu hỏi tư vấn hoặc câu trả lời khảo sát rồi nhấn Enter...",
                        show_label=False,
                        scale=6,
                    )
                    send_btn = gr.Button("Gửi", variant="primary", scale=1)
                    clear_btn = gr.Button("Làm mới", scale=1)

            with gr.Column(scale=5, elem_classes=["soft-panel"]):
                gr.HTML(
                    '<div class="panel-heading">'
                    f'<span class="panel-heading-title">{SVG_CHART} Thống kê Khảo sát Thị trường</span>'
                    '<span class="panel-heading-hint">Cập nhật trực tiếp</span>'
                    "</div>"
                )
                survey_kpis = gr.HTML(value=_render_survey_kpis(init_summary))
                survey_chart = gr.Plot(
                    value=create_survey_chart(init_df),
                    show_label=False,
                )
                survey_table = gr.Dataframe(
                    value=init_df,
                    headers=SURVEY_HEADERS,
                    interactive=False,
                    max_height=210,
                    label="Phản hồi khảo sát gần đây",
                )
                download_survey_csv = gr.DownloadButton(
                    label="Tải dữ liệu khảo sát CSV (Excel)",
                    value=str(SURVEY_CSV_PATH) if init_has_csv else None,
                    visible=init_has_csv,
                )

        dashboard_outputs = [survey_kpis, survey_chart, survey_table, download_survey_csv]
        outputs_all = [msg_box, chatbot_ui, survey_state, *dashboard_outputs]
        quick_outputs = [chatbot_ui, survey_state, *dashboard_outputs]

        send_btn.click(
            fn=handle_send,
            inputs=[msg_box, chatbot_ui, survey_state],
            outputs=outputs_all,
        )
        msg_box.submit(
            fn=handle_send,
            inputs=[msg_box, chatbot_ui, survey_state],
            outputs=outputs_all,
        )
        survey_btn.click(
            fn=handle_start_survey,
            inputs=[chatbot_ui, survey_state],
            outputs=[chatbot_ui, survey_state],
        )
        q1_btn.click(
            fn=lambda h, s: handle_quick_prompt("Tư vấn cách nhận biết hỏng và bảo quản trái cây sau thu hoạch?", h, s),
            inputs=[chatbot_ui, survey_state],
            outputs=quick_outputs,
        )
        q2_btn.click(
            fn=lambda h, s: handle_quick_prompt("Hướng dẫn cách sử dụng trang web phân loại trái cây?", h, s),
            inputs=[chatbot_ui, survey_state],
            outputs=quick_outputs,
        )
        q3_btn.click(
            fn=lambda h, s: handle_quick_prompt("Ngưỡng tin cậy 0.25 có ý nghĩa gì và khi nào nên chỉnh?", h, s),
            inputs=[chatbot_ui, survey_state],
            outputs=quick_outputs,
        )
        clear_btn.click(
            fn=handle_reset_chat,
            outputs=[chatbot_ui, survey_state],
        )

    return tuple(dashboard_outputs)


def build_floating_leaf_chat(dashboard_outputs: tuple) -> None:
    """Dựng bong bóng chat hình lá cây nổi ở góc dưới bên phải trên toàn trang."""
    gr.HTML(value=LEAF_FAB_HTML)

    with gr.Column(elem_id="leaf-chat-popup"):
        gr.HTML(value=LEAF_POPUP_HEADER_HTML)
        popup_state = gr.State({"active": False, "step": 0, "answers": {}})
        popup_chatbot = gr.Chatbot(
            value=[{"role": "assistant", "content": WELCOME_MESSAGE}],
            height=290,
            layout="bubble",
            show_label=False,
        )
        with gr.Row(elem_classes=["leaf-popup-quick"]):
            popup_survey_btn = gr.Button("Khảo sát 5 câu", variant="primary", size="sm")
            popup_tip_btn = gr.Button("Bảo quản", size="sm")
            popup_clear_btn = gr.Button("Làm mới", size="sm")
        with gr.Row(elem_classes=["leaf-popup-input"]):
            popup_msg = gr.Textbox(
                placeholder="Nhập câu hỏi hoặc trả lời...",
                show_label=False,
                scale=4,
            )
            popup_send = gr.Button("Gửi", variant="primary", size="sm", scale=1)

    outputs_all = [popup_msg, popup_chatbot, popup_state, *dashboard_outputs]
    quick_outputs = [popup_chatbot, popup_state, *dashboard_outputs]

    popup_send.click(
        fn=handle_send,
        inputs=[popup_msg, popup_chatbot, popup_state],
        outputs=outputs_all,
    )
    popup_msg.submit(
        fn=handle_send,
        inputs=[popup_msg, popup_chatbot, popup_state],
        outputs=outputs_all,
    )
    popup_survey_btn.click(
        fn=handle_start_survey,
        inputs=[popup_chatbot, popup_state],
        outputs=[popup_chatbot, popup_state],
    )
    popup_tip_btn.click(
        fn=lambda h, s: handle_quick_prompt("Tư vấn cách nhận biết hỏng và bảo quản trái cây sau thu hoạch?", h, s),
        inputs=[popup_chatbot, popup_state],
        outputs=quick_outputs,
    )
    popup_clear_btn.click(
        fn=handle_reset_chat,
        outputs=[popup_chatbot, popup_state],
    )
