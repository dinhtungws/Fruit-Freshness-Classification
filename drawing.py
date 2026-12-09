"""Vẽ khung phát hiện và nhãn tiếng Việt lên ảnh bằng Pillow."""

from PIL import Image, ImageDraw, ImageFont

from config import (
    COLOR_FRESH_RGB,
    COLOR_ROTTEN_RGB,
    COLOR_TEXT_RGB,
    FONT_CANDIDATES,
)


def load_vietnamese_font(font_size: int) -> ImageFont.ImageFont:
    """Tìm và nạp font hỗ trợ dấu tiếng Việt; dùng font mặc định nếu không có."""
    for font_path in FONT_CANDIDATES:
        if font_path.exists():
            try:
                return ImageFont.truetype(str(font_path), size=font_size)
            except OSError:
                continue
    return ImageFont.load_default()


def draw_detections(image: Image.Image, detections: list[dict]) -> Image.Image:
    """Vẽ khung chữ nhật và nhãn tiếng Việt (kèm %) nằm gọn trong ảnh."""
    annotated = image.copy()
    if not detections:
        return annotated

    img_w, img_h = annotated.size
    draw = ImageDraw.Draw(annotated)

    box_width = max(2, min(img_w, img_h) // 160)
    font_size = max(14, min(img_w, img_h) // 28)
    font = load_vietnamese_font(font_size)
    pad_x = max(6, font_size // 3)
    pad_y = max(3, font_size // 5)

    for det in detections:
        x1, y1, x2, y2 = [int(round(v)) for v in det["bbox"]]
        x1 = max(0, min(x1, img_w - 1))
        y1 = max(0, min(y1, img_h - 1))
        x2 = max(x1 + 1, min(x2, img_w))
        y2 = max(y1 + 1, min(y2, img_h))

        color = COLOR_ROTTEN_RGB if det["is_rotten"] else COLOR_FRESH_RGB
        draw.rectangle([x1, y1, x2, y2], outline=color, width=box_width)

        label = f"{det['status']} {det['confidence'] * 100:.0f}%"
        tb = draw.textbbox((0, 0), label, font=font)
        text_w = tb[2] - tb[0]
        text_h = tb[3] - tb[1]
        pill_w = text_w + 2 * pad_x
        pill_h = text_h + 2 * pad_y

        # Ưu tiên đặt nhãn ngay phía trên khung; nếu sát mép trên thì đặt vào bên trong khung
        pill_x1 = max(0, min(x1, img_w - pill_w))
        if y1 - pill_h >= 0:
            pill_y1 = y1 - pill_h
        else:
            pill_y1 = max(0, min(y1, img_h - pill_h))

        pill_x2 = min(img_w, pill_x1 + pill_w)
        pill_y2 = min(img_h, pill_y1 + pill_h)

        draw.rectangle([pill_x1, pill_y1, pill_x2, pill_y2], fill=color)
        draw.text(
            (pill_x1 + pad_x - tb[0], pill_y1 + pad_y - tb[1]),
            label,
            fill=COLOR_TEXT_RGB,
            font=font,
        )

    return annotated
