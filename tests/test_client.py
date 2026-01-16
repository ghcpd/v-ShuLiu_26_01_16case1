import tempfile
import unittest
from unittest import mock
import urllib.error
import urllib.request
from pathlib import Path

import app.client as client


class DummyResponse:
    def __init__(self, payload: bytes) -> None:
        self._payload = payload

    def read(self) -> bytes:
        return self._payload

    def __enter__(self) -> "DummyResponse":
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> bool:  # type: ignore[override]
        return False


class DownloadFileTests(unittest.TestCase):
    def test_download_writes_binary_and_uses_endpoint(self) -> None:
        captured = {}

        def fake_urlopen(request):
            captured["url"] = request.full_url
            captured["headers"] = dict(request.header_items())
            return DummyResponse(b"\x00\xffbinary")

        with tempfile.TemporaryDirectory() as tmpdir:
            out_path = Path(tmpdir) / "file.bin"
            with mock.patch.object(
                client,
                "load_settings",
                return_value={"file_content_endpoint": "https://api.example.com/v1/files/{file_id}/content"},
            ), mock.patch.object(urllib.request, "urlopen", side_effect=fake_urlopen):
                client.download_file("abc123", str(out_path))

            self.assertEqual(out_path.read_bytes(), b"\x00\xffbinary")
            self.assertEqual(captured["url"], "https://api.example.com/v1/files/abc123/content")
            self.assertEqual(captured["headers"], {})

    def test_download_writes_raw_bytes_even_if_json(self) -> None:
        payload = b'{"content":"text"}'

        with tempfile.TemporaryDirectory() as tmpdir:
            out_path = Path(tmpdir) / "file.json"
            with mock.patch.object(
                client,
                "load_settings",
                return_value={"file_content_endpoint": "https://api.example.com/v1/files/{file_id}/content"},
            ), mock.patch.object(urllib.request, "urlopen", return_value=DummyResponse(payload)):
                client.download_file("file-1", str(out_path))

            self.assertEqual(out_path.read_bytes(), payload)

    def test_http_error_is_propagated(self) -> None:
        def fake_urlopen(request):
            raise urllib.error.HTTPError(request.full_url, 404, "Not Found", hdrs=None, fp=None)

        with tempfile.TemporaryDirectory() as tmpdir:
            out_path = Path(tmpdir) / "missing.bin"
            with mock.patch.object(
                client,
                "load_settings",
                return_value={"file_content_endpoint": "https://api.example.com/v1/files/{file_id}/content"},
            ), mock.patch.object(urllib.request, "urlopen", side_effect=fake_urlopen):
                with self.assertRaises(urllib.error.HTTPError):
                    client.download_file("missing", str(out_path))

            self.assertFalse(out_path.exists())


if __name__ == "__main__":
    unittest.main()
