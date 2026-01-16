"""Tests for the file download client.

These tests validate the updated API contract:
- New endpoint: GET /v1/files/{file_id}/content
- Response: Raw binary data (not JSON)
- Errors: HTTPError propagation for non-2xx responses
"""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch, MagicMock
from http.client import HTTPResponse
from io import BytesIO
import urllib.error

from app.client import download_file, _get_endpoint_from_settings


class MockHTTPResponse:
    """Mock HTTP response that mimics urllib response object."""

    def __init__(self, data: bytes, status: int = 200, headers: dict = None):
        self.data = data
        self.status = status
        self.headers = headers or {}

    def read(self) -> bytes:
        return self.data

    def __enter__(self):
        return self

    def __exit__(self, *args):
        pass


class TestEndpointConfiguration(unittest.TestCase):
    """Tests for endpoint configuration."""

    def test_endpoint_uses_new_content_path(self):
        """Verify the endpoint uses the new /content path, not /retrieve_content."""
        endpoint = _get_endpoint_from_settings()
        self.assertIn("/content", endpoint)
        self.assertNotIn("/retrieve_content", endpoint)

    def test_endpoint_contains_file_id_placeholder(self):
        """Verify the endpoint template contains {file_id} placeholder."""
        endpoint = _get_endpoint_from_settings()
        self.assertIn("{file_id}", endpoint)


class TestDownloadFileHappyPath(unittest.TestCase):
    """Tests for successful file downloads."""

    def test_download_text_file(self):
        """Test downloading a simple text file."""
        test_content = b"Hello, World!"

        with tempfile.TemporaryDirectory() as tmpdir:
            out_path = Path(tmpdir) / "output.txt"

            with patch("app.client.urllib.request.urlopen") as mock_urlopen:
                mock_urlopen.return_value = MockHTTPResponse(test_content)

                download_file("test-id-123", str(out_path))

            # Verify file was written with correct binary content
            self.assertTrue(out_path.exists())
            self.assertEqual(out_path.read_bytes(), test_content)

    def test_download_binary_file(self):
        """Test downloading binary content (e.g., image/octet-stream)."""
        # Binary data with bytes that would corrupt if decoded as text
        binary_content = bytes([0x00, 0xFF, 0x89, 0x50, 0x4E, 0x47, 0x0D, 0x0A])

        with tempfile.TemporaryDirectory() as tmpdir:
            out_path = Path(tmpdir) / "output.bin"

            with patch("app.client.urllib.request.urlopen") as mock_urlopen:
                mock_urlopen.return_value = MockHTTPResponse(binary_content)

                download_file("binary-file-id", str(out_path))

            # Verify exact binary content is preserved
            self.assertTrue(out_path.exists())
            self.assertEqual(out_path.read_bytes(), binary_content)

    def test_download_large_binary_file(self):
        """Test downloading larger binary content."""
        # 1KB of mixed binary data
        binary_content = bytes(range(256)) * 4

        with tempfile.TemporaryDirectory() as tmpdir:
            out_path = Path(tmpdir) / "large.bin"

            with patch("app.client.urllib.request.urlopen") as mock_urlopen:
                mock_urlopen.return_value = MockHTTPResponse(binary_content)

                download_file("large-file-id", str(out_path))

            self.assertEqual(out_path.read_bytes(), binary_content)

    def test_download_with_auth_token(self):
        """Test that authorization token is properly sent."""
        test_content = b"authenticated content"

        with tempfile.TemporaryDirectory() as tmpdir:
            out_path = Path(tmpdir) / "auth_output.txt"

            with patch("app.client.urllib.request.urlopen") as mock_urlopen:
                mock_urlopen.return_value = MockHTTPResponse(test_content)

                download_file("auth-file-id", str(out_path), token="secret-token-123")

                # Verify the request was made with the auth header
                call_args = mock_urlopen.call_args
                request_obj = call_args[0][0]
                auth_header = request_obj.get_header("Authorization")
                self.assertEqual(auth_header, "Bearer secret-token-123")


class TestDownloadFileBinaryVsJSON(unittest.TestCase):
    """Tests ensuring we handle raw bytes, not JSON."""

    def test_no_json_parsing_occurs(self):
        """Verify that JSON-like content is written as-is, not parsed."""
        # This is valid JSON, but should be written as raw bytes
        json_like_content = b'{"content": "should not be extracted"}'

        with tempfile.TemporaryDirectory() as tmpdir:
            out_path = Path(tmpdir) / "json_like.txt"

            with patch("app.client.urllib.request.urlopen") as mock_urlopen:
                mock_urlopen.return_value = MockHTTPResponse(json_like_content)

                download_file("json-looking-file", str(out_path))

            # Content should be the full JSON string, not extracted
            self.assertEqual(out_path.read_bytes(), json_like_content)

    def test_binary_with_null_bytes(self):
        """Ensure null bytes don't cause issues (would fail with text handling)."""
        binary_with_nulls = b"start\x00middle\x00end"

        with tempfile.TemporaryDirectory() as tmpdir:
            out_path = Path(tmpdir) / "nulls.bin"

            with patch("app.client.urllib.request.urlopen") as mock_urlopen:
                mock_urlopen.return_value = MockHTTPResponse(binary_with_nulls)

                download_file("null-byte-file", str(out_path))

            self.assertEqual(out_path.read_bytes(), binary_with_nulls)

    def test_non_utf8_bytes(self):
        """Ensure non-UTF8 bytes are handled correctly."""
        # Invalid UTF-8 sequence
        non_utf8_content = b"\xff\xfe\x00\x01\x02\x03"

        with tempfile.TemporaryDirectory() as tmpdir:
            out_path = Path(tmpdir) / "non_utf8.bin"

            with patch("app.client.urllib.request.urlopen") as mock_urlopen:
                mock_urlopen.return_value = MockHTTPResponse(non_utf8_content)

                download_file("non-utf8-file", str(out_path))

            self.assertEqual(out_path.read_bytes(), non_utf8_content)


class TestDownloadFileErrorHandling(unittest.TestCase):
    """Tests for HTTP error handling."""

    def test_404_raises_http_error(self):
        """Test that 404 Not Found raises HTTPError."""
        with tempfile.TemporaryDirectory() as tmpdir:
            out_path = Path(tmpdir) / "not_found.txt"

            with patch("app.client.urllib.request.urlopen") as mock_urlopen:
                mock_urlopen.side_effect = urllib.error.HTTPError(
                    url="https://api.example.com/v1/files/missing-id/content",
                    code=404,
                    msg="Not Found",
                    hdrs={},
                    fp=BytesIO(b"File not found")
                )

                with self.assertRaises(urllib.error.HTTPError) as context:
                    download_file("missing-id", str(out_path))

                self.assertEqual(context.exception.code, 404)

    def test_401_raises_http_error(self):
        """Test that 401 Unauthorized raises HTTPError."""
        with tempfile.TemporaryDirectory() as tmpdir:
            out_path = Path(tmpdir) / "unauthorized.txt"

            with patch("app.client.urllib.request.urlopen") as mock_urlopen:
                mock_urlopen.side_effect = urllib.error.HTTPError(
                    url="https://api.example.com/v1/files/secret-id/content",
                    code=401,
                    msg="Unauthorized",
                    hdrs={},
                    fp=BytesIO(b"Authentication required")
                )

                with self.assertRaises(urllib.error.HTTPError) as context:
                    download_file("secret-id", str(out_path))

                self.assertEqual(context.exception.code, 401)

    def test_500_raises_http_error(self):
        """Test that 500 Internal Server Error raises HTTPError."""
        with tempfile.TemporaryDirectory() as tmpdir:
            out_path = Path(tmpdir) / "server_error.txt"

            with patch("app.client.urllib.request.urlopen") as mock_urlopen:
                mock_urlopen.side_effect = urllib.error.HTTPError(
                    url="https://api.example.com/v1/files/error-id/content",
                    code=500,
                    msg="Internal Server Error",
                    hdrs={},
                    fp=BytesIO(b"Server error")
                )

                with self.assertRaises(urllib.error.HTTPError) as context:
                    download_file("error-id", str(out_path))

                self.assertEqual(context.exception.code, 500)

    def test_url_error_propagates(self):
        """Test that network errors (URLError) propagate."""
        with tempfile.TemporaryDirectory() as tmpdir:
            out_path = Path(tmpdir) / "network_error.txt"

            with patch("app.client.urllib.request.urlopen") as mock_urlopen:
                mock_urlopen.side_effect = urllib.error.URLError("Network unreachable")

                with self.assertRaises(urllib.error.URLError):
                    download_file("network-fail-id", str(out_path))


class TestEndpointURLConstruction(unittest.TestCase):
    """Tests verifying the correct URL is constructed."""

    def test_correct_url_is_called(self):
        """Verify the request URL uses the new endpoint pattern."""
        with tempfile.TemporaryDirectory() as tmpdir:
            out_path = Path(tmpdir) / "url_test.txt"

            with patch("app.client.urllib.request.urlopen") as mock_urlopen:
                mock_urlopen.return_value = MockHTTPResponse(b"content")

                download_file("my-file-id", str(out_path))

                # Get the request object
                call_args = mock_urlopen.call_args
                request_obj = call_args[0][0]

                # Verify URL uses new endpoint pattern
                self.assertIn("/v1/files/my-file-id/content", request_obj.full_url)
                self.assertNotIn("/retrieve_content", request_obj.full_url)


if __name__ == "__main__":
    unittest.main()
