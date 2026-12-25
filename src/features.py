# src/features.py
# 기능 on/off 전용 설정 파일(features.json)

import copy
import json
import logging
import os

logger = logging.getLogger(__name__)

FILENAME = "features.json"

# 파일 안의 그룹 → 기능 이름
GROUPS = {
    "ai_monitor": ("hailo",),                                        # AI 칩 모니터
    "original":   ("weather", "cpu_monitor", "slideshow",            # 기존 기능
                   "console", "camera"),
}

# 화면을 점유하는 모드. 여러 개가 켜져 있으면 앞의 것 하나만 동작한다.
# weather(날씨 시계)는 다른 모드가 화면을 쓰지 않을 때의 기본 화면이다.
PRIORITY = ("camera", "slideshow", "console", "hailo", "cpu_monitor")


def _read(path: str) -> dict | None:
    if not os.path.exists(path):
        return None
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, dict) else None
    except (OSError, ValueError) as exc:
        logger.error("%s 읽기 실패: %s — config.json 설정을 사용합니다", FILENAME, exc)
        return None


def apply_file(config: dict, path: str) -> dict:
    """features.json의 스위치를 config의 '<기능>.enabled'에 덮어쓴다.

    파일이나 항목이 없으면 config.json 값을 그대로 둔다.
    """
    data = _read(path)
    if data is None:
        return config
    for group, names in GROUPS.items():
        for name in names:
            value = data.get(group, {}).get(name)
            if isinstance(value, bool):
                config.setdefault(name, {})["enabled"] = value
    return config


def save_file(config: dict, path: str):
    """웹 UI에서 바꾼 스위치를 features.json에 반영한다 (파일이 있을 때만)."""
    data = _read(path)
    if data is None:
        return
    for group, names in GROUPS.items():
        for name in names:
            enabled = config.get(name, {}).get("enabled")
            if isinstance(enabled, bool):
                data.setdefault(group, {})[name] = enabled
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def effective(config: dict) -> dict:
    """실행용 설정: 우선순위가 가장 높은 화면 모드 하나만 켠 복사본."""
    result = copy.deepcopy(config)
    active = None
    for name in PRIORITY:
        if not result.get(name, {}).get("enabled", False):
            continue
        if active is None:
            active = name
        else:
            result[name]["enabled"] = False
            logger.warning("'%s' 모드가 켜져 있어 '%s'는 실행하지 않습니다", active, name)
    return result
