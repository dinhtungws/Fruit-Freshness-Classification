"""Gói giao diện người dùng (UI) cho ứng dụng Gradio."""

from ui.tab_about import build_about_tab
from ui.tab_batch import build_batch_tab
from ui.tab_chatbot import build_chatbot_tab, build_floating_leaf_chat
from ui.tab_single import build_single_tab
from ui.theme import build_theme, load_asset_data_uri, load_css

__all__ = [
    "build_about_tab",
    "build_batch_tab",
    "build_chatbot_tab",
    "build_floating_leaf_chat",
    "build_single_tab",
    "build_theme",
    "load_asset_data_uri",
    "load_css",
]
