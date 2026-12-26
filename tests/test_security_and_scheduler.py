import base64
import json
import os
import tempfile
import unittest
from io import BytesIO
from unittest.mock import Mock, patch

import requests
from PIL import Image
from werkzeug.security import generate_password_hash

from src.console_image import run_command
from src.scheduler import WeatherClockScheduler
from src import web_config
from src import hailo_status
from src import features
from src import ip_overlay
from src.cpu_image import fan_style
from src.image_generator import save_animation
from src.push_client import GeekMagicClient
from src.hailo_image import generate_hailo_image
from camera_server import camera_server


class WebAuthTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False)
        json.dump(
            {"web_auth": {"username": "admin", "password_hash": generate_password_hash("secret")}},
            self.tmp,
        )
        self.tmp.close()
        self.old_config = web_config.CONFIG_FILE
        web_config.CONFIG_FILE = self.tmp.name
        self.client = web_config.app.test_client()

    def tearDown(self):
        web_config.CONFIG_FILE = self.old_config
        os.unlink(self.tmp.name)

    def test_request_without_credentials_is_rejected(self):
        response = self.client.get("/status")
        self.assertEqual(response.status_code, 401)

    def test_request_with_credentials_is_allowed(self):
        token = base64.b64encode(b"admin:secret").decode()
        response = self.client.get("/status", headers={"Authorization": f"Basic {token}"})
        self.assertEqual(response.status_code, 200)

    def test_settings_page_renders(self):
        with open(self.tmp.name) as f:
            stored = json.load(f)
        with open(self.tmp.name, "w") as f:
            json.dump({**web_config.get_default_config(), **stored}, f)
        token = base64.b64encode(b"admin:secret").decode()
        response = self.client.get("/", headers={"Authorization": f"Basic {token}"})
        self.assertEqual(response.status_code, 200)
        self.assertIn('name="hailo_enabled"', response.get_data(as_text=True))

    def test_non_ascii_wrong_password_is_rejected_without_server_error(self):
        token = base64.b64encode("admin:잘못된암호".encode("utf-8")).decode()
        response = self.client.get("/status", headers={"Authorization": f"Basic {token}"})
        self.assertEqual(response.status_code, 401)

    def test_config_stored_password_is_never_returned_in_plaintext(self):
        with open(self.tmp.name) as f:
            stored = json.load(f)
        self.assertNotIn("password", stored["web_auth"])
        self.assertNotEqual(stored["web_auth"]["password_hash"], "secret")


class WebAuthMigrationTests(unittest.TestCase):
    """구버전 평문 password 설정을 자동으로 해시로 마이그레이션하는지 검증"""

    def setUp(self):
        self.tmp = tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False)
        json.dump({"web_auth": {"username": "admin", "password": "legacy-secret"}}, self.tmp)
        self.tmp.close()
        self.old_config = web_config.CONFIG_FILE
        web_config.CONFIG_FILE = self.tmp.name
        self.client = web_config.app.test_client()

    def tearDown(self):
        web_config.CONFIG_FILE = self.old_config
        os.unlink(self.tmp.name)

    def test_legacy_plaintext_password_still_authenticates(self):
        token = base64.b64encode(b"admin:legacy-secret").decode()
        response = self.client.get("/status", headers={"Authorization": f"Basic {token}"})
        self.assertEqual(response.status_code, 200)

    def test_legacy_plaintext_password_is_rewritten_to_hash_on_disk(self):
        token = base64.b64encode(b"admin:legacy-secret").decode()
        self.client.get("/status", headers={"Authorization": f"Basic {token}"})

        with open(self.tmp.name) as f:
            stored = json.load(f)
        self.assertNotIn("password", stored["web_auth"])
        self.assertTrue(stored["web_auth"]["password_hash"])
        self.assertNotEqual(stored["web_auth"]["password_hash"], "legacy-secret")


class ConsoleCommandTests(unittest.TestCase):
    @patch("src.console_image.subprocess.run")
    def test_arbitrary_command_is_blocked_before_subprocess(self, subprocess_run):
        output = run_command("touch /tmp/should-not-exist")
        self.assertEqual(output, "[허용되지 않은 명령]")
        subprocess_run.assert_not_called()


class CameraAuthTests(unittest.TestCase):
    def setUp(self):
        self.old_token = camera_server.API_TOKEN
        camera_server.API_TOKEN = "camera-secret"
        self.client = camera_server.app.test_client()

    def tearDown(self):
        camera_server.API_TOKEN = self.old_token

    def test_missing_token_is_rejected(self):
        self.assertEqual(self.client.get("/health").status_code, 401)

    def test_valid_token_is_allowed(self):
        response = self.client.get("/health", headers={"X-API-Key": "camera-secret"})
        self.assertEqual(response.status_code, 200)


class WeatherPushTests(unittest.TestCase):
    @patch("src.image_generator.save_image", return_value=True)
    def test_cpu_restore_theme_does_not_block_weather_when_cpu_disabled(self, _save):
        push_client = Mock()
        push_client.is_online.return_value = True
        scheduler = WeatherClockScheduler(
            {
                "cpu_monitor": {"enabled": False, "restore_theme": 1},
                "camera": {"enabled": False},
                "slideshow": {"enabled": False},
                "night_mode": {"enabled": False},
            },
            Mock(),
            Mock(return_value=object()),
            push_client,
        )
        scheduler._weather_cache = {"temp": 20}

        scheduler._update_display()

        push_client.push_image.assert_called_once()


class HailoStatusTests(unittest.TestCase):
    def test_read_timeout_means_busy(self):
        with patch.object(hailo_status.requests, "get",
                          side_effect=requests.exceptions.ReadTimeout):
            self.assertEqual(hailo_status._read_llm()["state"], "BUSY")

    def test_connection_error_means_off(self):
        with patch.object(hailo_status.requests, "get",
                          side_effect=requests.exceptions.ConnectionError):
            self.assertEqual(hailo_status._read_llm()["state"], "OFF")

    def test_image_renders_without_any_data(self):
        self.assertEqual(generate_hailo_image({"state": "OFF"}).size, (240, 240))

    def test_loop_alternates_ai_chip_and_cpu_without_weather(self):
        scheduler = WeatherClockScheduler(
            {"hailo": {"enabled": True, "show_sec": 30, "cpu_sec": 30}},
            Mock(), Mock(), Mock(),
        )
        scheduler._running = True
        frames, waits = [], []

        def wait(seconds):
            waits.append(seconds)
            scheduler._running = len(waits) < 2

        scheduler._push_hailo_frame = frames.append
        scheduler._wait_hailo = wait
        scheduler._hailo_loop()

        self.assertEqual(frames, ["hailo", "cpu"])
        self.assertEqual(waits, [30, 30])


class FeatureSwitchTests(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.path = os.path.join(self.dir.name, features.FILENAME)

    def _write(self, data):
        with open(self.path, "w") as f:
            json.dump(data, f)

    def test_file_overrides_config(self):
        self._write({"ai_monitor": {"hailo": False}, "original": {"console": True}})
        config = features.apply_file({"hailo": {"enabled": True, "show_sec": 30}}, self.path)
        self.assertEqual(config["hailo"], {"enabled": False, "show_sec": 30})
        self.assertTrue(config["console"]["enabled"])

    def test_missing_file_keeps_config(self):
        config = features.apply_file({"hailo": {"enabled": True}}, self.path)
        self.assertTrue(config["hailo"]["enabled"])
        features.save_file(config, self.path)
        self.assertFalse(os.path.exists(self.path))

    def test_web_change_is_saved_to_file(self):
        self._write({"ai_monitor": {"hailo": True}})
        features.save_file({"hailo": {"enabled": False}}, self.path)
        self.assertFalse(features.apply_file({}, self.path)["hailo"]["enabled"])

    def test_only_highest_priority_mode_runs(self):
        config = {"hailo": {"enabled": True}, "slideshow": {"enabled": True}}
        active = features.effective(config)
        self.assertTrue(active["slideshow"]["enabled"])
        self.assertFalse(active["hailo"]["enabled"])
        self.assertTrue(config["hailo"]["enabled"])


class IpOverlayTests(unittest.TestCase):
    def test_ip_is_drawn_at_top_without_changing_original(self):
        original = Image.new("RGB", (240, 240), (200, 0, 0))
        with patch.object(ip_overlay, "local_ip", return_value="192.168.0.10"):
            result = ip_overlay.draw_ip(original, "192.168.0.20")
        self.assertNotEqual(result.getpixel((120, 2)), (200, 0, 0))
        self.assertEqual(result.getpixel((120, 30)), (200, 0, 0))
        self.assertEqual(original.getpixel((120, 2)), (200, 0, 0))

    def test_image_is_unchanged_when_ip_is_unknown(self):
        original = Image.new("RGB", (240, 240))
        with patch.object(ip_overlay, "local_ip", return_value=None):
            self.assertIs(ip_overlay.draw_ip(original, "x"), original)


class FanDotTests(unittest.TestCase):
    def test_faster_fan_blinks_faster(self):
        speeds = [fan_style(rpm)[1] for rpm in (2000, 4000, 6000, 9000)]
        self.assertEqual(speeds, sorted(speeds, reverse=True))
        self.assertEqual(len({fan_style(rpm)[0] for rpm in (2000, 4000, 6000, 9000)}), 4)

    def test_stopped_or_unknown_fan_does_not_blink(self):
        self.assertIsNone(fan_style(0)[1])
        self.assertIsNone(fan_style(None)[1])

    def test_pushed_gif_keeps_animation(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "a.gif")
            on = Image.new("RGB", (240, 240), (0, 0, 0))
            off = on.copy()
            on.putpixel((217, 22), (255, 0, 0))
            save_animation([on, off], path, 300)
            data = GeekMagicClient({"device_ip": "127.0.0.1"})._render(path)
        with Image.open(BytesIO(data)) as result:
            self.assertEqual(result.n_frames, 2)
            self.assertEqual(result.info["duration"], 300)


if __name__ == "__main__":
    unittest.main()
