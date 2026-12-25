# src/hailo_image.py
# GeekMagic 화면용 Hailo AI 칩 모니터 (240×240)

from PIL import Image, ImageDraw

from src.cpu_image import (
    SIZE, BLACK, PANEL, WHITE, MUTED, CYAN, PINK, YELLOW, VIOLET,
    _font, _glow_text,
)

STATE_COLORS = {"IDLE": CYAN, "BUSY": YELLOW, "OFF": PINK}


def _temp_color(value):
    if value < 60:
        return CYAN
    if value < 75:
        return YELLOW
    return PINK


def _fit(draw, text, size, width):
    """폭에 맞을 때까지 글자 크기를 줄이고, 그래도 넘치면 잘라낸다."""
    while size > 14 and draw.textlength(text, font=_font(size)) > width:
        size -= 1
    while len(text) > 1 and draw.textlength(text, font=_font(size)) > width:
        text = text[:-1]
    return text, _font(size)


def generate_hailo_image(status: dict = None) -> Image.Image:
    if status is None:
        from src.hailo_status import get_hailo_status
        status = get_hailo_status()

    img = Image.new("RGBA", (SIZE, SIZE), (*BLACK, 255))
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle((9, 9, 230, 230), radius=15, outline=(*VIOLET, 180), width=2)

    title = (status.get("arch") or "HAILO").replace("HAILO", "HAILO-").rstrip("-")
    draw.text((20, 15), title, font=_font(19), fill=(*WHITE, 255))
    state = status.get("state", "OFF")
    draw.text((220, 16), state, font=_font(17),
              fill=(*STATE_COLORS.get(state, PINK), 255), anchor="ra")
    draw.line((15, 43, 225, 43), fill=(*CYAN, 170), width=2)

    draw.text((20, 51), "CHIP TEMP", font=_font(14), fill=(*MUTED, 255))
    temp = status.get("temp")
    if temp is None:
        _glow_text(img, (120, 98), "--", _font(56), PINK, 6, "mm")
    else:
        _glow_text(img, (120, 98), f"{temp:.1f}°C", _font(54), _temp_color(temp), 6, "mm")

    draw.rounded_rectangle((14, 128, 226, 175), radius=10, fill=(*PANEL, 255), outline=(*CYAN, 150))
    draw.text((24, 132), "MODEL", font=_font(12), fill=(*MUTED, 255))
    if status.get("model"):
        model = status["model"]
    else:
        model = {"IDLE": "not loaded", "BUSY": "in use"}.get(state, "--")
    model, font = _fit(draw, model, 20, 196)
    draw.text((120, 160), model, font=font, fill=(*CYAN, 255), anchor="mm")

    draw.rounded_rectangle((14, 182, 117, 222), radius=10, fill=(*PANEL, 255), outline=(*YELLOW, 150))
    draw.rounded_rectangle((123, 182, 226, 222), radius=10, fill=(*PANEL, 255), outline=(*VIOLET, 150))
    for x, label, value, color in (
        (65, "PCIe", status.get("pcie"), YELLOW),
        (174, "FIRMWARE", status.get("firmware"), VIOLET),
    ):
        draw.text((x, 192), label, font=_font(11), fill=(*MUTED, 255), anchor="mm")
        draw.text((x, 209), value or "--", font=_font(16), fill=(*color, 255), anchor="mm")
    return img.convert("RGB")
