"""Cấu hình và hằng số dùng chung cho ứng dụng phân loại độ tươi trái cây."""

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "best.pt"
ASSETS_DIR = BASE_DIR / "assets"
CSS_PATH = ASSETS_DIR / "style.css"
SURVEY_CSV_PATH = BASE_DIR / "data" / "market_survey_results.csv"

APP_TITLE = "Phân loại độ tươi của trái cây"
APP_SUBTITLE = "Hỗ trợ phân loại chất lượng sau thu hoạch"

SERVER_HOST = "127.0.0.1"
SERVER_PORT = 7860

DEFAULT_CONF = 0.25
MIN_CONF = 0.05
MAX_CONF = 0.95
CONF_STEP = 0.05

# Khớp đúng model.names thực tế của best.pt: {0: 'fresh', 1: 'rotten'}
ROTTEN_CLASSES = {"rotten"}
CLASS_STATUS_VI = {
    "fresh": "Tươi",
    "rotten": "Hỏng",
}

# Màu sắc vẽ khung (RGB)
COLOR_FRESH_RGB = (22, 163, 74)
COLOR_ROTTEN_RGB = (220, 38, 38)
COLOR_TEXT_RGB = (255, 255, 255)

# Tiêu đề cột bảng
SINGLE_TABLE_HEADERS = ["Loại", "Tình trạng", "Độ tin cậy (%)"]
BATCH_TABLE_HEADERS = [
    "Tên ảnh",
    "Số trái tươi",
    "Số trái hỏng",
    "Tổng phát hiện",
    "Tỷ lệ tươi (%)",
    "Kết luận",
    "Thời gian (ms)",
]
SURVEY_HEADERS = [
    "Thời gian",
    "Đối tượng",
    "Loại trái cây quan tâm",
    "Khó khăn hiện tại",
    "Mức sẵn sàng (1-5)",
    "Góp ý / Chi phí mong muốn",
]

# Danh sách font ưu tiên hỗ trợ đầy đủ dấu tiếng Việt trên Windows
FONT_CANDIDATES = [
    Path(r"C:\Windows\Fonts\arialbd.ttf"),
    Path(r"C:\Windows\Fonts\arial.ttf"),
    Path(r"C:\Windows\Fonts\segoeui.ttf"),
    Path(r"C:\Windows\Fonts\tahoma.ttf"),
]
