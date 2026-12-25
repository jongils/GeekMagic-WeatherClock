[← README](../README.md)

# 상세 설정 (`config.json`)

전체 예시는 [`config.example.json`](../config.example.json)에 있습니다.

## 기본 설정

| 항목 | 설명 | 기본값 |
|------|------|--------|
| `device_ip` | GeekMagic 장치 IP 주소 | — |
| `city` | 날씨 조회 도시명 (OpenWeatherMap 기준) | `Seoul` |
| `api_key` | OpenWeatherMap API Key | `""` (없으면 샘플 데이터) |
| `temp_unit` | 온도 단위 `metric`(°C) / `imperial`(°F) | `metric` |
| `time_format` | 시간 형식 `24h` / `12h` | `24h` |
| `refresh_interval_sec` | 날씨 화면 업데이트 주기 (초) | `60` |
| `weather_interval_min` | 날씨 API 호출 주기 (분) | `10` |
| `push_timeout_sec` | 장치 전송 타임아웃 (초) | `8` |
| `push_retries` | 전송 실패 시 재시도 횟수 | `3` |
| `web_port` | 웹 설정 화면 포트 | `8080` |
| `web_auth` | 웹 로그인 계정 | — (필수) |
| `night_mode` | 지정한 시간대(`start`~`end`)에는 화면 전송 중단 | 꺼짐 |

## CPU 모니터 (`cpu_monitor`)

| 항목 | 설명 | 기본값 |
|------|------|--------|
| `show_sec` | CPU 화면 표시 시간 (초) | `10` |
| `rest_sec` | 날씨 또는 내장 테마 표시 시간 (초) | `50` |
| `restore_theme` | CPU 화면 뒤에 보여줄 화면 (`0`=날씨, 그 외=내장 테마 번호) | `1` |

## 슬라이드쇼 (`slideshow`)

| 항목 | 설명 | 기본값 |
|------|------|--------|
| `folder` | 사진 폴더 경로 (본인 폴더로 변경) | `/home/pi/Pictures` |
| `show_sec` | 사진 1장 표시 시간 (초) | `10` |
| `rest_sec` | 사진 사이 내장 테마 표시 시간 (`0`=연속 재생) | `0` |
| `shuffle` | 랜덤 순서 | `false` |
| `restore_theme` | 사진 사이에 보여줄 내장 테마 번호 | `1` |

## 콘솔 출력 (`console`)

| 항목 | 설명 | 기본값 |
|------|------|--------|
| `command` | 실행할 명령 | Pi 상태 조회 명령 |
| `label` | 제목 글자 | `""` |
| `refresh_sec` | 연속 표시일 때 갱신 주기 (초) | `5` |
| `show_sec` | 교대 표시일 때 표시 시간 (초) | `30` |
| `rest_sec` | `0`=연속 표시, 그 외=내장 테마와 교대 | `0` |
| `restore_theme` | 교대할 내장 테마 번호 | `1` |

보안을 위해 `src/console_image.py`의 `ALLOWED_COMMANDS`에 등록한 명령만 실행합니다. 처음에는 `vcgencmd measure_temp && free -h && df -h /` 하나만 등록되어 있어, 웹 화면의 다른 예시 명령(`ps aux` 등)을 고르면 "허용되지 않은 명령"이 표시됩니다.

## 카메라 슬라이드쇼 (`camera`)

`camera_server/`를 실행 중인 장치(다른 Pi 등)에서 사진을 받아 표시합니다.

| 항목 | 설명 | 기본값 |
|------|------|--------|
| `server_url` | 카메라 서버 주소 (`http://IP:PORT`) | — |
| `api_token` | 카메라 서버 토큰 (서버의 `CAMERA_API_TOKEN`과 같아야 함) | — |
| `show_sec` | 사진 1장 표시 시간 (초) | `10` |
| `restore_theme` | 끝난 뒤 보여줄 내장 테마 번호 | `1` |

카메라 서버는 `camera_server/install.sh`로 설치하며, 이때 입력한 토큰을 `camera.api_token`에도 넣습니다.

## AI 칩 모니터 (`hailo`)

| 항목 | 설명 | 기본값 |
|------|------|--------|
| `show_sec` | AI 칩 화면 표시 시간 (초) | `30` |
| `cpu_sec` | Pi CPU 화면 표시 시간 (초) | `30` |

## 비밀번호

`config.json`에는 비밀번호 원문이 아니라 해시(scrypt) 값만 저장합니다. 예전 방식의 `password` 항목이 남아 있으면 첫 접속 때 자동으로 해시로 바꾸고 원문은 지웁니다. 비밀번호를 잊었다면 `hash_password.py`로 다시 만들어 넣으세요.
