# GeekMagic SmallTV Ultra — Weather Clock & System Monitor

Raspberry Pi에서 AI 칩 상태, CPU 상태, 날씨, 사진 등을 GeekMagic SmallTV Ultra 화면에 보여주는 프로그램입니다. 장치 펌웨어는 고치지 않습니다. 보내는 화면의 상단에는 Raspberry Pi의 IP가 표시됩니다.

[English](docs/README.en.md)

| AI 칩 모니터 | Pi CPU 모니터 | 날씨 + 시계 |
|:---:|:---:|:---:|
| ![AI 칩 화면](docs/screenshots/hailo-monitor.jpg) | ![CPU 모니터 화면](docs/screenshots/cpu-monitor.jpg) | ![날씨+시계 화면](docs/screenshots/weather-clock.jpg) |

## 준비물

- Raspberry Pi (Python 3.10 이상)
- GeekMagic SmallTV Ultra (펌웨어 Ultra-V9.0.x), Pi와 같은 네트워크
- 날씨 화면을 쓸 경우: OpenWeatherMap API Key (무료)
- AI 칩 화면을 쓸 경우: Hailo AI 칩과 HailoRT 시스템 패키지(`python3-h10-hailort`). Hailo-10H에서 확인했습니다.

## 처음 설치하기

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

## 화면 선택하기 (`features.json`)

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

## CPU 화면의 팬 속도 점

CPU 화면 오른쪽 위의 점은 Pi 5 쿨링팬 속도를 나타냅니다. 화면을 보낼 때의 속도이며, 다음에 보낼 때 갱신됩니다.

| 팬 속도 (RPM) | 점 색 | 깜빡임 |
|--------------|------|--------|
| 0 또는 알 수 없음 | 회색 | 없음 |
| 3500 미만 | 하늘색 | 느림 (1초) |
| 3500 ~ 5499 | 초록색 | 0.6초 |
| 5500 ~ 7499 | 노란색 | 빠름 (0.3초) |
| 7500 이상 | 분홍색 | 매우 빠름 (0.12초) |

## 웹 설정 화면

브라우저에서 `http://[라즈베리파이 IP]:[web_port]`로 접속해 `admin`(`web_auth.username`)과 설치할 때 정한 비밀번호를 입력합니다. 화면 켜기·끄기와 표시 시간을 바꿀 수 있습니다.

날씨 API Key와 도시를 바꾸거나 설정 파일을 직접 고친 경우에는 서비스를 다시 시작해야 합니다.

## 문제가 생겼을 때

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

> 서비스가 실행 중일 때 `cpu_monitor.py`를 따로 실행하지 마세요. 화면을 서로 덮어씁니다.

## 더 알아보기

- [상세 설정](docs/configuration.md) — `config.json`의 모든 항목
- [개발자 문서](docs/development.md) — 프로젝트 구조, 아키텍처, HTTP API, 테스트

## License

MIT
