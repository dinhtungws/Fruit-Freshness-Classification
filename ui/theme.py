"""Thiết lập theme Gradio, nạp CSS và mã hóa ảnh tĩnh giao diện web."""

import base64

import gradio as gr

from config import ASSETS_DIR, CSS_PATH


def build_theme() -> gr.themes.Soft:
    """Tạo theme sáng với tông màu chủ đạo xanh lá và font hệ thống."""
    return gr.themes.Soft(
        primary_hue="emerald",
        secondary_hue="green",
        neutral_hue="slate",
        radius_size="md",
        spacing_size="md",
        font=(
            gr.themes.Font("Inter"),
            gr.themes.Font("Segoe UI"),
            gr.themes.Font("system-ui"),
            gr.themes.Font("sans-serif"),
        ),
    )


def load_css() -> str:
    """Đọc nội dung CSS từ assets/style.css."""
    if CSS_PATH.exists():
        return CSS_PATH.read_text(encoding="utf-8")
    return ""


def load_asset_data_uri(filename: str) -> str:
    """Đọc ảnh trong assets/ và trả về chuỗi data URI để hiển thị ổn định offline."""
    path = ASSETS_DIR / filename
    if not path.exists():
        return ""
    encoded = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:image/jpeg;base64,{encoded}"
