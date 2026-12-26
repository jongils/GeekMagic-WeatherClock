# src/ip_overlay.py
# 모든 화면 상단 중앙에 이 장비(Pi)의 IP를 작게 표시

import socket

from PIL import Image, ImageDraw

from src.cpu_image import BLACK, MUTED, _font


def local_ip(device_ip: str) -> str | None:
    """GeekMagic 장치와 통신할 때 사용하는 이 장비의 IP."""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            # UDP connect는 패킷을 보내지 않고 사용할 경로만 정한다
            sock.connect((device_ip.split(":")[0], 80))
            return sock.getsockname()[0]
    except OSError:
        return None


def draw_ip(image: Image.Image, device_ip: str) -> Image.Image:
    """상단 중앙에 IP를 그린 복사본을 반환한다. IP를 알 수 없으면 원본 그대로."""
    ip = local_ip(device_ip)
    if not ip:
        return image
    result = image.convert("RGB")
    draw = ImageDraw.Draw(result)
    font = _font(11)
    half = draw.textlength(ip, font=font) / 2 + 5
    draw.rounded_rectangle((120 - half, 1, 120 + half, 15), radius=6, fill=BLACK)
    draw.text((120, 8), ip, font=font, fill=MUTED, anchor="mm")
    return result
