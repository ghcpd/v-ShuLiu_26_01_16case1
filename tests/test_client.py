import tempfile
import urllib.error
import urllib.request
from pathlib import Path
from types import SimpleNamespace
from unittest import TestCase, mock

from app import client


class _FakeResponse:
    def __init__(self, content: bytes, status: int = 200):
        self._content = content
        self._status = status

    def read(self) -> bytes:
        return self._content

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def getcode(self):  # mimic urllib response API
        return self._status

    @property
    def status(self):  # pragma: no cover - compatibility; not used by client
        return self._status


class DownloadFileTests(TestCase):
    def test_download_file_uses_updated_endpoint_and_writes_binary(self):
        file_id = "abc123"
        endpoint_template = "https://example.local/v1/files/{file_id}/content"
        expected_url = "https://example.local/v1/files/abc123/content"
        binary_payload = b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR"

        with tempfile.TemporaryDirectory() as tmpdir:
            out_path = Path(tmpdir) / "out.bin"

            with mock.patch.object(client, "load_settings", return_value={"file_content_endpoint": endpoint_template}):
                captured = {}

                def fake_urlopen(request: urllib.request.Request):
                    captured["url"] = getattr(request, "full_url", request)
                    return _FakeResponse(binary_payload)

                with mock.patch.object(urllib.request, "urlopen", side_effect=fake_urlopen):
                    client.download_file(file_id, str(out_path))

            self.assertEqual(captured.get("url"), expected_url)
            self.assertTrue(out_path.exists())
            self.assertEqual(out_path.read_bytes(), binary_payload)

    def test_download_file_handles_non_utf8_binary_without_decoding(self):
        file_id = "bin"
        endpoint_template = "https://example.local/v1/files/{file_id}/content"
        expected_bytes = bytes([0xFF, 0xFE, 0xFD, 0xFC])

        with tempfile.TemporaryDirectory() as tmpdir:
            out_path = Path(tmpdir) / "raw.bin"

            with mock.patch.object(client, "load_settings", return_value={"file_content_endpoint": endpoint_template}):
                with mock.patch.object(urllib.request, "urlopen", return_value=_FakeResponse(expected_bytes)):
                    client.download_file(file_id, str(out_path))

            self.assertEqual(out_path.read_bytes(), expected_bytes)

    def test_download_file_propagates_http_error(self):
        file_id = "missing"
        endpoint_template = "https://example.local/v1/files/{file_id}/content"
        error_url = endpoint_template.replace("{file_id}", file_id)
        http_error = urllib.error.HTTPError(error_url, 404, "Not Found", hdrs=None, fp=None)

        with mock.patch.object(client, "load_settings", return_value={"file_content_endpoint": endpoint_template}):
            with mock.patch.object(urllib.request, "urlopen", side_effect=http_error):
                with self.assertRaises(urllib.error.HTTPError) as exc_info:
                    client.download_file(file_id, "out.tmp")
        self.assertEqual(exc_info.exception.code, 404)
        self.assertIn("Not Found", str(exc_info.exception))

    def test_endpoint_fallback_in_client_defaults_to_content_path(self):
        # When settings do not specify the endpoint, client should fall back to the new `/content` path
        with mock.patch.object(client, "load_settings", return_value={}):
            endpoint = client._get_endpoint_from_settings()
        self.assertTrue(endpoint.endswith("/content"))
        self.assertIn("{file_id}", endpoint)
