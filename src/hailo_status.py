# src/hailo_status.py
# Hailo AI 칩 상태 수집 (칩 온도, PCIe 링크, hailo-ollama 상태)

import glob
import logging
import os
import threading

import requests

logger = logging.getLogger(__name__)

OLLAMA_URL = "http://127.0.0.1:8000"
_device_lock = threading.Lock()
_last_model = None


def _read_chip() -> dict:
    """칩 온도/아키텍처/펌웨어. 장치를 점유하지 않도록 읽고 바로 release 한다."""
    info = {"temp": None, "arch": None, "firmware": None}
    try:
        from hailo_platform import Device  # 시스템 패키지(python3-h10-hailort)
        with _device_lock:
            device = Device()
            try:
                control = device.control
                temperature = control.get_chip_temperature()
                info["temp"] = max(temperature.ts0_temperature,
                                   temperature.ts1_temperature)
                board = control.identify()
                info["arch"] = str(board.device_architecture)
                info["firmware"] = str(board.firmware_version).split()[0]
            finally:
                device.release()
    except Exception as exc:
        logger.warning("Hailo 칩 정보 읽기 실패: %s", exc)
    return info


def _read_pcie() -> str | None:
    """sysfs에서 PCIe 링크 속도/레인 수를 읽는다. 예: '8GT x1'"""
    for path in glob.glob("/sys/class/hailo_chardev/*/device"):
        try:
            with open(os.path.join(path, "current_link_speed")) as f:
                speed = f.read().split()[0].removesuffix(".0")
            with open(os.path.join(path, "current_link_width")) as f:
                width = f.read().strip()
            return f"{speed}GT x{width}"
        except (OSError, IndexError):
            continue
    return None


def _read_llm(url: str = OLLAMA_URL, timeout: float = 2.0) -> dict:
    """hailo-ollama 상태.

    hailo-ollama는 추론 중에는 /api/ps에 응답하지 않으므로, 연결은 되는데
    응답 시간이 초과되면 BUSY로 판단한다(추정값). 이때 모델명은 마지막으로
    확인한 값을 사용한다.
    """
    global _last_model
    try:
        response = requests.get(f"{url}/api/ps", timeout=timeout)
        response.raise_for_status()
        models = response.json().get("models", [])
        _last_model = models[0]["name"] if models else None
        return {"state": "IDLE", "model": _last_model}
    except requests.exceptions.ReadTimeout:
        return {"state": "BUSY", "model": _last_model}
    except Exception:
        return {"state": "OFF", "model": None}


def get_hailo_status() -> dict:
    return {**_read_chip(), "pcie": _read_pcie(), **_read_llm()}
