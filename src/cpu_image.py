# src/cpu_image.py
# 작은 GeekMagic 화면용 심플 CPU 모니터 (240×240)

from PIL import Image, ImageDraw, ImageFont, ImageFilter
import glob
import os
import psutil

SIZE = 240
BLACK = (1, 2, 6)
PANEL = (8, 13, 24)
WHITE = (244, 249, 255)
MUTED = (145, 166, 188)
CYAN = (40, 244, 255)
PINK = (255, 65, 177)
YELLOW = (255, 225, 70)
VIOLET = (188, 121, 255)

# 팬 속도 표시 점: (이 RPM 미만, 색, 켜짐/꺼짐 시간 ms)
FAN_LEVELS = (
    (3500, CYAN, 1000),
    (5500, (70, 240, 120), 600),
    (7500, YELLOW, 300),
    (float("inf"), PINK, 120),
)
DOT_BOX = (213, 18, 222, 27)

FONT_PATHS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/nunito-sans/NunitoSans-VariableFont_YTLC,opsz,wdth,wght.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
]


def _font(size):
    for path in FONT_PATHS:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def _color(value):
    if value < 55:
        return CYAN
    if value < 80:
        return YELLOW
    return PINK


def read_fan_rpm():
    """Pi 5 쿨링팬 RPM. 팬 센서가 없으면 None."""
    for path in glob.glob("/sys/class/hwmon/hwmon*/fan1_input"):
        try:
            with open(path) as f:
                return int(f.read())
        except (OSError, ValueError):
            continue
    return None


def fan_style(rpm):
    """RPM → (점 색, 깜빡임 ms). 팬이 멈췄거나 알 수 없으면 깜빡이지 않는다."""
    if not rpm:
        return MUTED, None
    return next((color, ms) for limit, color, ms in FAN_LEVELS if rpm < limit)


def generate_cpu_frames():
    """CPU 화면의 (프레임 목록, 프레임당 ms). 팬이 돌면 점이 켜지고 꺼지는 2프레임."""
    color, blink_ms = fan_style(read_fan_rpm())
    on = generate_cpu_image(color)
    if blink_ms is None:
        return [on], None
    off = on.copy()
    ImageDraw.Draw(off).ellipse(DOT_BOX, fill=BLACK)
    return [on, off], blink_ms


def _glow_text(img, xy, text, font, color, radius=5, anchor=None):
    glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.text(xy, text, font=font, fill=(*color, 220), anchor=anchor)
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(radius)))
    ImageDraw.Draw(img).text(xy, text, font=font, fill=(*color, 255), anchor=anchor)


def generate_cpu_image(dot_color=None) -> Image.Image:
    if dot_color is None:
        dot_color = fan_style(read_fan_rpm())[0]
    cpu = psutil.cpu_percent(interval=1)
    mem = psutil.virtual_memory().percent
    disk = psutil.disk_usage("/").percent
    try:
        with open("/sys/class/thermal/thermal_zone0/temp") as f:
            temp = int(f.read()) / 1000
    except Exception:
        temp = 0.0

    img = Image.new("RGBA", (SIZE, SIZE), (*BLACK, 255))
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle((9, 9, 230, 230), radius=15, outline=(*PINK, 180), width=2)

    draw.text((23, 14), "PI 5 MONITOR", font=_font(17), fill=(*WHITE, 255))
    draw.ellipse(DOT_BOX, fill=(*dot_color, 255))
    draw.line((15, 42, 225, 42), fill=(*CYAN, 170), width=2)

    draw.text((18, 58), "CPU", font=_font(22), fill=(*CYAN, 255))
    _glow_text(img, (220, 51), f"{cpu:.0f}%", _font(58), _color(cpu), 6, "ra")

    draw.rounded_rectangle((14, 121, 226, 158), radius=10, fill=(*PANEL, 255), outline=(*YELLOW, 150))
    draw.text((25, 128), "TEMP", font=_font(16), fill=(*MUTED, 255))
    draw.text((214, 123), f"{temp:.1f}°C", font=_font(30), fill=(*YELLOW, 255), anchor="ra")

    draw.rounded_rectangle((14, 171, 111, 222), radius=10, fill=(*PANEL, 255), outline=(*CYAN, 150))
    draw.rounded_rectangle((129, 171, 226, 222), radius=10, fill=(*PANEL, 255), outline=(*VIOLET, 150))
    draw.text((25, 176), "MEM", font=_font(14), fill=(*WHITE, 255))
    draw.text((101, 206), f"{mem:.0f}%", font=_font(27), fill=(*CYAN, 255), anchor="rm")
    draw.text((140, 176), "DISK", font=_font(14), fill=(*WHITE, 255))
    draw.text((216, 206), f"{disk:.0f}%", font=_font(27), fill=(*VIOLET, 255), anchor="rm")
    return img.convert("RGB")
