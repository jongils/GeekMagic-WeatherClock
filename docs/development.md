[← README](../README.md)

# 개발자 문서

## 프로젝트 구조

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
│   ├── ip_overlay.py        # 화면 상단 IP 표시
│   ├── scheduler.py         # 화면 순서 관리
│   └── web_config.py        # 웹 설정 서버
├── camera_server/           # (별도 Pi) 카메라 서버
├── templates/index.html     # 웹 설정 화면
├── tests/                   # 테스트
└── docs/                    # 문서와 그림
```

테스트 실행: `venv/bin/python3 -m unittest tests.test_security_and_scheduler`

## 아키텍처

```
main.py
  ├── [scheduler thread]    날씨+시계 이미지 → 전송 (매 refresh_interval_sec초)
  ├── [hailo thread]        AI 칩 화면(show_sec) → Pi CPU 화면(cpu_sec) → 반복
  ├── [cpu-monitor thread]  날씨/내장 테마(rest_sec) → CPU 화면(show_sec) → 반복
  ├── [slideshow thread]    사진 리사이즈 → 전송 → 반복
  ├── [camera thread]       저장된 촬영 사진 → 전송 → 반복
  ├── [console thread]      명령 실행 → 이미지 전송 → 반복
  └── [Flask]               웹 설정 화면 (web_port)
```

- 전송 직전에 `src/ip_overlay.py`가 화면 상단 중앙에 Pi의 IP를 넣습니다. 장치 내장 테마 화면에는 표시되지 않습니다.
- CPU 화면은 팬 속도 점을 깜빡이기 위해 GIF(`cpu_status.gif`)로, 나머지는 JPEG(`weather_clock.jpg`)로 보냅니다.
- 모든 전송은 `threading.Lock`(`_push_lock`)으로 한 번에 하나씩 처리합니다.
- 화면 모드의 우선순위는 `src/features.py`의 `PRIORITY`에서 정합니다. 시작할 때와 웹에서 저장할 때 가장 앞선 모드 하나만 켭니다.
- 날씨 화면은 `features.json`의 `weather`가 `false`이거나 다른 모드가 켜져 있으면 전송하지 않습니다.
- `src/*.py`나 `templates/index.html`을 고친 뒤에는 서비스를 다시 시작합니다.
- AI 칩 상태는 `hailo_platform`(칩 온도, 펌웨어), sysfs(PCIe 링크), `http://127.0.0.1:8000/api/ps`(모델, 상태)에서 읽습니다.

## 장치 HTTP API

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

## 웹 서버 엔드포인트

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

## 관련 기록

- [개발 로그](../geekmagic-dev-log.md)
