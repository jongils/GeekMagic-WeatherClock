[← 한국어 README](../README.md)

# GeekMagic SmallTV Ultra — Weather Clock & System Monitor

### Overview

This project pushes real-time weather, clock, CPU stats, slideshows, camera-captured photos, and console output as 240×240 images to a GeekMagic SmallTV Ultra display from a Raspberry Pi 5. It uses only the device's built-in HTTP API — no firmware modification required.

### AI Chip Monitor and Feature Switches

The `hailo` mode alternates a Hailo AI chip status screen and a Pi CPU screen (30 s each). Which screens run is set in `features.json` (copy `features.example.json`), grouped into `ai_monitor` and `original` features; it overrides the `enabled` values in `config.json`. Only one screen mode runs at a time: `camera` > `slideshow` > `console` > `hailo` > `cpu_monitor`. Restart the service after editing the file. The AI chip screen needs the HailoRT system package, so create the venv with `--system-site-packages`. See the [Korean README](../README.md) for details.

| AI Chip Monitor |
|:---:|
| ![AI chip screen](screenshots/hailo-monitor.jpg) |

### Screenshots

Current display design — large, high-legibility text on a minimal neon frame. These are live screenshots rendered from the running code via the `/preview` endpoint.

| Weather + Clock | CPU Monitor |
|:---:|:---:|
| ![Weather and clock screen](screenshots/weather-clock.jpg) | ![CPU monitor screen](screenshots/cpu-monitor.jpg) |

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

![Web config UI](screenshots/web-config-ui.png)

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

### Developer documentation

Project structure, architecture and HTTP APIs are described in [development.md](development.md) (Korean).

### Known Limitations

- External images can only be displayed in Photo Album mode (`theme=3`)
- Static screens are uploaded as `weather_clock.jpg`; the animated CPU screen uses `cpu_status.gif`
- `img.json` periodically resets to the internal saved path; the file content itself must be overwritten

### License

MIT

---

*Last updated: 2026-12-26*
