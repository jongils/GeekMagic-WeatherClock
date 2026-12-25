# GeekMagic SmallTV Ultra — Weather Clock & System Monitor

> Raspberry Pi 5와 GeekMagic SmallTV Ultra를 연동하는 날씨 시계 + 시스템 모니터 프로젝트  
> A weather clock and system monitor for GeekMagic SmallTV Ultra, powered by Raspberry Pi 5

---

## 한국어

### 이 프로그램은 무엇인가요?

Raspberry Pi가 240×240 화면 이미지를 만들어 같은 공유기에 연결된 GeekMagic SmallTV Ultra로 보내는 프로그램입니다. 장치의 펌웨어는 고치지 않고, 장치에 원래 있는 HTTP 기능만 사용합니다.

### 화면 미리보기

| AI 칩 모니터 | Pi CPU 모니터 | 날씨 + 시계 |
|:---:|:---:|:---:|
| ![AI 칩 화면](docs/screenshots/hailo-monitor.jpg) | ![CPU 모니터 화면](docs/screenshots/cpu-monitor.jpg) | ![날씨+시계 화면](docs/screenshots/weather-clock.jpg) |

### 준비물

- Raspberry Pi (Python 3.10 이상)
- GeekMagic SmallTV Ultra (펌웨어 Ultra-V9.0.x), Pi와 같은 네트워크
- 날씨 화면을 쓸 경우: OpenWeatherMap API Key (무료)
- AI 칩 화면을 쓸 경우: Hailo AI 칩과 HailoRT 시스템 패키지(`python3-h10-hailort`). Hailo-10H에서 확인했습니다.

### 처음 설치하기

**1. 내려받고 패키지 설치**

```bash
git clone https://github.com/jongils/GeekMagic-WeatherClock.git
cd GeekMagic-WeatherClock
python3 -m venv --system-site-packages venv
venv/bin/pip install -r requirements.txt
```

`--system-site-packages`가 있어야 시스템에 설치된 Hailo 라이브러리를 사용할 수 있습니다.

**2. 설정 파일 두 개 만들기**

```bash
cp config.example.json config.json       # 세부 설정 (장치 IP, 비밀번호 등)
cp features.example.json features.json   # 어떤 화면을 켤지
```

**3. 웹 로그인 비밀번호 만들기**

```bash
venv/bin/python3 hash_password.py
```

비밀번호를 입력하면 `scrypt:...`로 시작하는 긴 문자열이 나옵니다. 이 문자열을 복사해 둡니다.

**4. `config.json` 고치기** (`nano config.json`)

| 항목 | 넣을 값 |
|------|--------|
| `device_ip` | GeekMagic의 IP (공유기 관리 화면에서 확인) |
| `web_auth.password_hash` | 3번에서 복사한 문자열 |
| `web_port` | 8080을 다른 프로그램이 쓰면 8081 등으로 변경 |
| `api_key` | 날씨 화면을 쓸 때만 입력 (없으면 샘플 날씨가 표시됨) |

**5. 실행하기**

```bash
venv/bin/python3 main.py      # 시험 실행 (종료: Ctrl+C)
bash install.sh               # 부팅할 때 자동 실행되게 등록
```

`install.sh`는 마지막에 8080 포트 주소를 안내합니다. `web_port`를 바꿨다면 바꾼 번호로 접속하세요.

### 화면 선택하기 (`features.json`)

어떤 화면을 켤지는 이 파일 하나에서 정합니다. `ai_monitor`는 AI 칩 모니터, `original`은 원래부터 있던 기능입니다. `true`는 켜기, `false`는 끄기입니다.

```json
{
  "ai_monitor": {
    "hailo": true
  },
  "original": {
    "weather": true,
    "cpu_monitor": false,
    "slideshow": false,
    "console": false,
    "camera": false
  }
}
```

파일을 고친 뒤에는 서비스를 다시 시작해야 적용됩니다.

```bash
sudo systemctl restart weather-clock
```

| 이름 | 화면 |
|------|------|
| `hailo` | AI 칩 상태와 Pi CPU 상태를 번갈아 표시 |
| `weather` | 날씨 + 시계 (다른 화면이 없을 때 나오는 기본 화면) |
| `cpu_monitor` | 날씨(또는 장치 내장 테마)와 Pi CPU 상태를 번갈아 표시 |
| `slideshow` | 폴더 속 사진을 차례로 표시 |
| `console` | 온도·메모리·디스크 명령 결과를 글자로 표시 |
| `camera` | 별도 카메라 서버에서 찍은 사진을 차례로 표시 |

**자주 쓰는 조합** (나머지는 `false`)

| 원하는 화면 | 켤 항목 |
|------------|--------|
| AI 칩 + Pi CPU | `hailo` |
| 날씨 시계만 | `weather` |
| 날씨 + Pi CPU | `weather`, `cpu_monitor` (`config.json`의 `cpu_monitor.restore_theme`는 `0`) |
| 사진 액자 | `slideshow` |

**알아둘 점**

- 화면 모드를 여러 개 켜면 **하나만** 동작합니다. 순서는 `camera` > `slideshow` > `console` > `hailo` > `cpu_monitor`입니다.
- `features.json`이 있으면 `config.json`의 `enabled` 값보다 우선합니다. 파일이 없으면 `config.json` 값을 따릅니다.
- 웹 화면에서 켜고 끈 내용도 `features.json`에 저장됩니다. (`weather`는 파일에서만 바꿉니다.)

### AI 칩 모니터

AI 칩 화면과 Pi CPU 화면을 각각 30초씩 번갈아 표시합니다. 이 모드에서는 날씨 화면이 나오지 않습니다.

| AI 칩 화면 항목 | 뜻 |
|----------------|----|
| CHIP TEMP | 칩 온도. 60°C 미만 하늘색, 75°C 미만 노란색, 그 이상 분홍색 |
| IDLE / BUSY / OFF | 추론 서버(`hailo-ollama`)가 대기 중 / 작업 중 / 꺼짐 |
| MODEL | 메모리에 올라온 AI 모델. 없으면 `not loaded` |
| PCIe | 칩과 Pi의 연결 속도 |
| FIRMWARE | 칩 펌웨어 버전 |

- BUSY는 추론 서버가 제시간에 응답하지 않으면 작업 중으로 판단하는 **추정값**입니다. 작업 중에는 모델 이름 대신 `in use`가 나올 수 있습니다.
- 화면은 30초마다 바뀌며, 표시되는 동안에는 수치가 갱신되지 않습니다.
- NPU 사용률은 HailoRT 5.1.1 + Hailo-10H + `hailo-ollama` 환경에서 값이 나오지 않아 표시하지 않습니다.
- 표시 시간은 웹 화면의 "AI 칩 모니터"나 `config.json`의 `hailo`에서 바꿉니다.

| 항목 | 설명 | 기본값 |
|------|------|--------|
| `hailo.show_sec` | AI 칩 화면 표시 시간 (초) | `30` |
| `hailo.cpu_sec` | Pi CPU 화면 표시 시간 (초) | `30` |

### 웹 설정 화면

브라우저에서 `http://[라즈베리파이 IP]:[web_port]`로 접속하고, `config.json`의 `web_auth.username`(기본 `admin`)과 3번에서 정한 비밀번호를 입력합니다.

![웹 설정 UI](docs/screenshots/web-config-ui.png)

> 위 그림은 AI 칩 모니터를 추가하기 전의 화면입니다. 지금은 "AI 칩 모니터" 카드가 있고, 미리보기 탭은 "AI 칩 화면"과 "CPU 화면"입니다.

저장 버튼을 누르면 화면 켜기·끄기와 표시 시간은 다음 순서부터 반영됩니다. 다만 **날씨 API Key와 도시는 서비스를 다시 시작해야** 반영됩니다. `config.json`, `features.json`, 코드 파일을 직접 고친 경우에도 다시 시작해야 합니다.

### 상세 설정 (`config.json`)

전체 예시는 [`config.example.json`](config.example.json)에 있습니다.

#### 기본 설정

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

#### CPU 모니터 (`cpu_monitor`)

| 항목 | 설명 | 기본값 |
|------|------|--------|
| `show_sec` | CPU 화면 표시 시간 (초) | `10` |
| `rest_sec` | 날씨 또는 내장 테마 표시 시간 (초) | `50` |
| `restore_theme` | CPU 화면 뒤에 보여줄 화면 (`0`=날씨, 그 외=내장 테마 번호) | `1` |

#### 슬라이드쇼 (`slideshow`)

| 항목 | 설명 | 기본값 |
|------|------|--------|
| `folder` | 사진 폴더 경로 (본인 폴더로 변경) | `/home/pi/Pictures` |
| `show_sec` | 사진 1장 표시 시간 (초) | `10` |
| `rest_sec` | 사진 사이 내장 테마 표시 시간 (`0`=연속 재생) | `0` |
| `shuffle` | 랜덤 순서 | `false` |
| `restore_theme` | 사진 사이에 보여줄 내장 테마 번호 | `1` |

#### 콘솔 출력 (`console`)

| 항목 | 설명 | 기본값 |
|------|------|--------|
| `command` | 실행할 명령 | Pi 상태 조회 명령 |
| `label` | 제목 글자 | `""` |
| `refresh_sec` | 연속 표시일 때 갱신 주기 (초) | `5` |
| `show_sec` | 교대 표시일 때 표시 시간 (초) | `30` |
| `rest_sec` | `0`=연속 표시, 그 외=내장 테마와 교대 | `0` |
| `restore_theme` | 교대할 내장 테마 번호 | `1` |

보안을 위해 `src/console_image.py`의 `ALLOWED_COMMANDS`에 등록한 명령만 실행합니다. 처음에는 `vcgencmd measure_temp && free -h && df -h /` 하나만 등록되어 있어, 웹 화면의 다른 예시 명령(`ps aux` 등)을 고르면 "허용되지 않은 명령"이 표시됩니다.

#### 카메라 슬라이드쇼 (`camera`)

`camera_server/`를 실행 중인 장치(다른 Pi 등)에서 사진을 받아 표시합니다.

| 항목 | 설명 | 기본값 |
|------|------|--------|
| `server_url` | 카메라 서버 주소 (`http://IP:PORT`) | — |
| `api_token` | 카메라 서버 토큰 (서버의 `CAMERA_API_TOKEN`과 같아야 함) | — |
| `show_sec` | 사진 1장 표시 시간 (초) | `10` |
| `restore_theme` | 끝난 뒤 보여줄 내장 테마 번호 | `1` |

카메라 서버는 `camera_server/install.sh`로 설치하며, 이때 입력한 토큰을 `camera.api_token`에도 넣습니다.

### 비밀번호

`config.json`에는 비밀번호 원문이 아니라 해시(scrypt) 값만 저장합니다. 예전 방식의 `password` 항목이 남아 있으면 첫 접속 때 자동으로 해시로 바꾸고 원문은 지웁니다. 비밀번호를 잊었다면 `hash_password.py`로 다시 만들어 넣으세요.

### 문제가 생겼을 때

| 증상 | 확인할 것 |
|------|----------|
| 장치 화면이 바뀌지 않음 | `device_ip` 확인, 장치와 Pi가 같은 네트워크인지 확인 |
| 웹 화면이 열리지 않음 | `web_port` 번호 확인, 다른 프로그램이 쓰는 포트인지 `ss -ltnp`로 확인 |
| 로그인 창에서 `503` | `web_auth.password_hash`가 비어 있음 |
| 설정을 바꿨는데 그대로임 | 서비스 재시작, `features.json` 값 확인 (`config.json`보다 우선) |
| AI 칩 온도가 `--` | `ls /dev/hailo0`, `hailortcli fw-control identify` 확인, venv를 `--system-site-packages`로 만들었는지 확인 |
| AI 칩 상태가 `OFF` | `systemctl status hailo-ollama` |

```bash
systemctl status weather-clock        # 실행 상태
journalctl -u weather-clock -f        # 실시간 로그
```

> `main.py`(서비스)가 실행 중일 때 `cpu_monitor.py`를 따로 실행하지 마세요. 두 프로그램이 장치 화면을 서로 덮어씁니다. `cpu_monitor.py`는 서비스 없이 CPU 화면만 시험할 때 쓰며, 파일 안의 `DEVICE_IP`를 먼저 고쳐야 합니다.

---

### 개발자 참고

#### 프로젝트 구조

```
├── main.py                  # 시작 파일
├── cpu_monitor.py           # CPU 모니터 단독 실행용
├── config.example.json      # 세부 설정 예시
├── features.example.json    # 화면 켜기·끄기 예시
├── install.sh               # systemd 서비스 등록
├── hash_password.py         # 웹 비밀번호 해시 생성
├── src/
│   ├── features.py          # features.json 읽기·저장, 우선순위
│   ├── hailo_status.py      # AI 칩 상태 수집
│   ├── hailo_image.py       # AI 칩 화면 그리기
│   ├── cpu_image.py         # CPU 화면 그리기
│   ├── weather_api.py       # OpenWeatherMap 연동
│   ├── image_generator.py   # 날씨+시계 화면 그리기
│   ├── slideshow.py         # 사진 처리
│   ├── console_image.py     # 명령 결과 화면 그리기
│   ├── camera_client.py     # 카메라 서버 클라이언트
│   ├── push_client.py       # GeekMagic 전송
│   ├── scheduler.py         # 화면 순서 관리
│   └── web_config.py        # 웹 설정 서버
├── camera_server/           # (별도 Pi) 카메라 서버
├── templates/index.html     # 웹 설정 화면
├── tests/                   # 테스트
└── docs/screenshots/        # README 그림
```

테스트 실행: `venv/bin/python3 -m unittest tests.test_security_and_scheduler`

#### 장치 HTTP API

| 엔드포인트 | 설명 |
|-----------|------|
| `POST /doUpload?dir=/image/` | 이미지 업로드 (multipart/form-data) |
| `GET /set?theme=N` | 테마 전환 (3=포토앨범, 1·2·4~7=내장 테마) |
| `GET /set?img=/image//파일명` | 표시 이미지 지정 (theme=3 상태에서만 유효) |
| `GET /app.json` | 현재 테마 조회 |
| `GET /img.json` | 현재 표시 이미지 경로 조회 |
| `GET /v.json` | 펌웨어 버전 조회 |

- `requests` 라이브러리는 ESP8266의 `Content-Length` 중복 헤더 버그 때문에 장치 통신에 쓸 수 없어 `http.client`를 사용합니다.
- `/set?theme=3&img=...`처럼 합치면 장치가 `img=`를 무시합니다. 업로드 → 테마 전환 → 이미지 지정을 **세 번의 요청**으로 나눠야 합니다.

#### 웹 서버 엔드포인트

| 경로 | 설명 |
|------|------|
| `GET /` | 설정 화면 |
| `POST /config` | 설정 저장 |
| `GET /status` | 장치 연결 상태 |
| `GET /push-now` | 화면 즉시 전송 (AI 칩 모드에서는 AI 칩 화면) |
| `GET /preview?type=hailo\|cpu\|weather` | 화면 미리보기 |
| `GET /slideshow-info?folder=` | 폴더의 사진 수 |
| `GET /console-preview?command=&label=` | 명령 결과 미리보기 |
| `GET /camera/status`, `GET /camera/photos`, `GET /camera/photo/<파일명>` | 카메라 상태·사진 조회 |
| `POST /camera/capture` | 촬영 |
| `DELETE /camera/delete/<파일명>`, `DELETE /camera/delete-all` | 사진 삭제 |

---

## English

### Overview

This project pushes real-time weather, clock, CPU stats, slideshows, camera-captured photos, and console output as 240×240 images to a GeekMagic SmallTV Ultra display from a Raspberry Pi 5. It uses only the device's built-in HTTP API — no firmware modification required.

### AI Chip Monitor and Feature Switches

The `hailo` mode alternates a Hailo AI chip status screen and a Pi CPU screen (30 s each). Which screens run is set in `features.json` (copy `features.example.json`), grouped into `ai_monitor` and `original` features; it overrides the `enabled` values in `config.json`. Only one screen mode runs at a time: `camera` > `slideshow` > `console` > `hailo` > `cpu_monitor`. Restart the service after editing the file. The AI chip screen needs the HailoRT system package, so create the venv with `--system-site-packages`. See the Korean section above for details.

| AI Chip Monitor |
|:---:|
| ![AI chip screen](docs/screenshots/hailo-monitor.jpg) |

### Screenshots

Current display design — large, high-legibility text on a minimal neon frame. These are live screenshots rendered from the running code via the `/preview` endpoint.

| Weather + Clock | CPU Monitor |
|:---:|:---:|
| ![Weather and clock screen](docs/screenshots/weather-clock.jpg) | ![CPU monitor screen](docs/screenshots/cpu-monitor.jpg) |

### Display Modes

| Mode | Content |
|------|---------|
| Weather + Clock (custom) | Pillow-rendered weather and clock image pushed to device |
| GeekMagic Built-in Theme | Device's own weather/clock display (selectable theme 1–7) |
| CPU Monitor | CPU usage, memory, disk, temperature, uptime |
| Slideshow | Cycles through photos from a local folder |
| Camera Capture Slideshow | Cycles through photos captured by a USB camera server (e.g. another Pi) |
| Console Output | Renders shell command output as a live display |

### Display Priority

```
Camera > Local Slideshow > Console > AI Chip Monitor > CPU Monitor > Weather + Clock
```

### Requirements

- Raspberry Pi (Python 3.10+)
- GeekMagic SmallTV Ultra (firmware Ultra-V9.0.x)
- Same local network
- OpenWeatherMap API Key (free tier; falls back to dummy data if not provided)

### Installation

```bash
# 1. Clone the repository
git clone https://github.com/jongils/GeekMagic-WeatherClock.git
cd GeekMagic-WeatherClock

# 2. Create virtual environment and install dependencies
python3 -m venv --system-site-packages venv
venv/bin/pip install -r requirements.txt

# 3. Create configuration file (required — see table below)
cp config.example.json config.json
nano config.json

# 4. (Optional) Register as systemd service for auto-start on boot
bash install.sh
```

> **⚠️ You must edit `config.json` after cloning.**  
> The repository ships with placeholder values — the service will not connect to your device until these are set.

| Key | Default | What to set |
|-----|---------|-------------|
| `device_ip` | `192.168.x.x` | Your GeekMagic device's actual IP address |
| `city` | `Seoul` | City name for weather lookup (OpenWeatherMap format) |
| `api_key` | `""` | Your OpenWeatherMap API Key (optional; falls back to dummy data) |
| `slideshow.folder` | `/home/pi/Pictures` | Path to your photo folder for slideshow |

To find your device IP, check your router's admin page or run `arp -a`.

### Configuration (`config.json`)

#### Core Settings

| Key | Description | Default |
|-----|-------------|---------|
| `device_ip` | GeekMagic device IP address | — |
| `city` | City name for weather (OpenWeatherMap format) | `Seoul` |
| `api_key` | OpenWeatherMap API Key | `""` (uses dummy data if empty) |
| `temp_unit` | Temperature unit: `metric` (°C) or `imperial` (°F) | `metric` |
| `time_format` | Clock format: `24h` or `12h` | `24h` |
| `refresh_interval_sec` | Display update interval (seconds) | `60` |
| `weather_interval_min` | Weather API fetch interval (minutes) | `10` |
| `push_timeout_sec` | Device push request timeout (seconds) | `8` |
| `push_retries` | Retry attempts on push failure | `3` |
| `web_port` | Web config UI port | `8080` |
| `web_auth` | HTTP Basic auth credentials for the web UI/API | — (required) |
| `night_mode.enabled` | Suppress pushes during specified hours | `false` |

#### CPU Monitor (`cpu_monitor`)

| Key | Description | Default |
|-----|-------------|---------|
| `enabled` | Enable alternating CPU monitor display | `false` |
| `show_sec` | Duration to show CPU screen (seconds) | `10` |
| `rest_sec` | Duration to show GeekMagic built-in theme (seconds) | `50` |
| `restore_theme` | Built-in theme number to restore after CPU (0 = custom weather) | `1` |

#### Slideshow (`slideshow`)

| Key | Description | Default |
|-----|-------------|---------|
| `enabled` | Enable slideshow | `false` |
| `folder` | Path to photo folder | `/home/pi/Pictures` |
| `show_sec` | Duration to show each photo (seconds) | `10` |
| `rest_sec` | Built-in theme display time between photos (0 = continuous) | `0` |
| `shuffle` | Randomize photo order | `false` |
| `restore_theme` | Built-in theme number to show between photos | `1` |

#### Console Output (`console`)

| Key | Description | Default |
|-----|-------------|---------|
| `enabled` | Enable console output display | `false` |
| `command` | Shell command to execute | Pi status command |
| `label` | Title bar text (omit to show command prefix) | `""` |
| `refresh_sec` | Continuous mode: re-run interval (seconds) | `5` |
| `show_sec` | Alternating mode: console display duration (seconds) | `30` |
| `rest_sec` | 0 = continuous display; N = alternating (theme duration in seconds) | `0` |
| `restore_theme` | Built-in theme number to restore after console (alternating mode) | `1` |

#### Camera Capture Slideshow (`camera`)

Periodically pulls photos from a separate USB camera server (e.g. another Raspberry Pi running `camera_server/`) and displays them as a slideshow. Takes priority over the local-folder slideshow.

| Key | Description | Default |
|-----|-------------|---------|
| `enabled` | Enable camera slideshow | `false` |
| `server_url` | Camera server address (`http://IP:PORT`) | — |
| `api_token` | Camera server auth token (must match `CAMERA_API_TOKEN`) | — |
| `show_sec` | Duration to show each photo (seconds) | `10` |
| `restore_theme` | Built-in theme number to restore after slideshow | `1` |

### Usage

**Main service**
```bash
venv/bin/python3 main.py
```
Web config UI: `http://[raspberry-pi-ip]:8080`

#### Accessing the web config UI

Open the address above from a browser on the same network to see the settings page below. On first visit, the browser prompts for HTTP Basic auth — enter the username/password configured in `web_auth` in `config.json` to unlock the page.

![Web config UI](docs/screenshots/web-config-ui.png)

The preview card at the top renders the AI chip and CPU screens live via the `/preview` API, followed by core settings (IP, city, units), night mode, and toggles/options for CPU monitor, slideshow, camera, and console output. Changes take effect immediately after saving at the bottom.

The web UI and APIs require HTTP Basic authentication configured through `web_auth` in `config.json`. Passwords are never stored in plaintext — `config.json` only holds a salted hash (scrypt) generated by [werkzeug](https://pypi.org/project/Werkzeug/)'s `generate_password_hash`.

Generate the hash with the bundled `hash_password.py` and paste it into `config.json`:

```bash
venv/bin/python3 hash_password.py
Password: (hidden input)
scrypt:32768:8:1$....
```

```json
"web_auth": {
  "username": "jongils",
  "password_hash": "scrypt:32768:8:1$..."
}
```

> A `config.json` with an older plaintext `password` field still works — the server hashes it automatically on the first request and removes the plaintext value.

Console rendering only executes commands explicitly registered in `src/console_image.py`'s `ALLOWED_COMMANDS`; arbitrary shell strings are rejected.

The camera server requires `CAMERA_API_TOKEN`. It must match `camera.api_token` in the main service's `config.json`; `camera_server/install.sh` prompts for it during installation.

All features (slideshow, CPU monitor, console output) can be toggled via the web UI or `config.json`.

| Action | When it takes effect |
|--------|---------------------|
| **Enable** a feature (toggle ON) | Thread starts immediately on save |
| **Disable** a feature (toggle OFF) | Thread stops within 1 second + display auto-restored |
| Change numeric/string settings | Applied at the start of the next cycle (no restart needed) |

When a feature is disabled, its thread exits immediately and the device display is automatically restored to the configured `restore_theme` (built-in theme or custom weather screen).

> **Warning 1**: Running `cpu_monitor.py` while `main.py` is active causes a race condition — both processes fight over the device theme. Use the integrated scheduler in `main.py` instead.

> **Warning 2 (restart required after code changes)**: Changes saved in the web UI apply at runtime (the weather API key and city need a restart); manual edits to `config.json` or `features.json`, and any changes to `src/*.py` or `templates/index.html` require a service restart to take effect. Python modules are loaded into memory at startup and are not reloaded automatically when files change on disk. (Flask templates are re-read per request, but Python code is not.)
> ```bash
> sudo systemctl restart weather-clock
> ```

**CPU Monitor standalone (only when main.py is NOT running)**
```bash
venv/bin/python3 cpu_monitor.py
```
Cycles: CPU stats → built-in theme → repeat / Stop with `Ctrl+C`

### Project Structure

```
├── main.py                  # Entry point (integrated multi-thread scheduler)
├── cpu_monitor.py           # Standalone CPU monitor (use only without main.py)
├── config.json              # Configuration file
├── requirements.txt
├── install.sh               # systemd service registration script
├── hash_password.py         # Tool to generate web_auth.password_hash
├── src/
│   ├── weather_api.py       # OpenWeatherMap API integration
│   ├── image_generator.py   # Pillow weather+clock image renderer
│   ├── cpu_image.py         # Pillow CPU monitor image renderer
│   ├── slideshow.py         # Slideshow image processing (resize, EXIF, cache)
│   ├── console_image.py     # Shell command output → 240×240 image renderer
│   ├── camera_client.py     # HTTP client for the camera server (capture/download)
│   ├── push_client.py       # GeekMagic HTTP API client
│   ├── scheduler.py         # Multi-thread scheduler (display priority coordination)
│   └── web_config.py        # Flask web config server
├── camera_server/           # (runs on a separate Pi) USB camera capture server
│   ├── camera_server.py
│   └── install.sh
├── templates/
│   └── index.html           # Web config UI
├── docs/screenshots/         # Screenshots used in this README
└── cache/
    ├── current.jpg          # Current weather+clock image
    ├── cpu_current.jpg      # Current CPU monitor image
    ├── slideshow/           # Processed slideshow image cache
    ├── camera_feed/         # Downloaded camera slideshow cache
    └── console/             # Console output image cache
```

### Architecture

```
main.py
  ├── [scheduler thread]    Weather image → Push every N seconds
  │     └─ Skipped when slideshow/console/CPU/camera is displaying
  ├── [cpu-monitor thread]  Built-in theme(rest_sec) → CPU Push(show_sec) → restore → repeat
  ├── [slideshow thread]    Resize photo → Push(show_sec) → [theme(rest_sec)] → repeat
  ├── [camera thread]       Download photo from camera server → Push(show_sec) → repeat
  ├── [console thread]      Run command → render image → Push → wait → repeat
  │     Continuous: refresh every N sec / Alternating: theme → console → repeat
  └── [Flask thread]        Web config UI (port 8080)

All pushes are serialized via threading.Lock (_push_lock)
```

### Key Device API Endpoints

| Endpoint | Description |
|----------|-------------|
| `POST /doUpload?dir=/image/` | Upload image (multipart/form-data) |
| `GET /set?theme=N` | Switch theme (3=photo album, 1·2·4–7=built-in) |
| `GET /set?img=/image//filename` | Set display image (only valid in theme=3) |
| `GET /app.json` | Query current theme |
| `GET /img.json` | Query current display image path |
| `GET /v.json` | Query firmware version |

> **Note 1**: The `requests` library cannot be used due to an ESP8266 firmware bug that sends duplicate `Content-Length` headers. This project uses `http.client` directly.  
> **Note 2**: `/set?theme=3&img=...` combined query — the ESP8266 firmware silently ignores the `img=` parameter. Always send as **three separate requests**: upload → `set?theme=3` → `set?img=`.

### Web Config UI Endpoints

| Path | Description |
|------|-------------|
| `GET /` | Settings main page |
| `POST /config` | Save settings |
| `GET /status` | Device connection status + current time (JSON) |
| `GET /push-now` | Force an immediate weather+clock update |
| `GET /preview?type=hailo\|cpu\|weather` | Instantly render a live preview of the weather+clock or CPU screen from current code |
| `GET /slideshow-info?folder=` | Return the photo count for a given folder |
| `GET /console-preview?command=&label=` | Instantly render and return a preview of a command's output |
| `GET /camera/status` | Camera server connection status + saved photo count |
| `POST /camera/capture` | Trigger a capture on the camera server |
| `GET /camera/photos` | List captured photos |
| `GET /camera/photo/<filename>` | Return a captured photo file |
| `DELETE /camera/delete/<filename>` | Delete one captured photo |
| `DELETE /camera/delete-all` | Delete all captured photos |

### Known Limitations

- External images can only be displayed in Photo Album mode (`theme=3`)
- The device always references `weather_clock.jpg` internally — the filename cannot be changed
- `img.json` periodically resets to the internal saved path; the file content itself must be overwritten

### License

MIT

---

*Last updated: 2026-12-26*
