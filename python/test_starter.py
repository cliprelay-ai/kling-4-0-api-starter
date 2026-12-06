import io
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import starter as s


@patch.object(s, "api")
class Tests(unittest.TestCase):
    def test_video(self, api):
        api.return_value = {"task_id": "v"}
        self.assertEqual(s.kling("pan"), "v")
        self.assertNotIn("first_frame_url", api.call_args.args[1])
        s.kling("pan", "1080p", ["https://a", "https://b"])
        body = api.call_args.args[1]
        self.assertEqual((body["first_frame_url"], body["last_frame_url"]), ("https://a", "https://b"))

    def test_images(self, api):
        api.return_value = {"data": [{"url": "https://image"}]}
        for tier in ("1K", "2K", "4K"):
            self.assertEqual(s.image("cat", tier), "https://image")
            self.assertEqual(api.call_args.args[1]["resolution"], tier)

    def test_poll_download(self, api):
        api.side_effect = [{"status": "in_progress"}, {"status": "completed", "video_url": "https://file"}]
        with tempfile.TemporaryDirectory() as d, patch.object(s.time, "sleep"), patch.object(s, "urlopen") as get:
            get.return_value = io.BytesIO(b"movie")
            path = Path(d) / "out"
            s.download(s.poll("v"), path)
            get.assert_called_once_with("https://file", timeout=120)
            self.assertEqual(path.read_bytes(), b"movie")

    def test_failed(self, api):
        api.return_value = {"status": "failed", "refund_status": "pending_review"}
        with self.assertRaisesRegex(RuntimeError, "pending_review"):
            s.poll("v")
