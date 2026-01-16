"""Comprehensive tests for the updated file download client.

These tests verify:
1. Correct endpoint/path usage (via mocked HTTP calls)
2. Correct handling of binary content vs old JSON assumptions
3. Proper error propagation for non-2xx responses
"""

import pytest
import urllib.request
import urllib.error
from pathlib import Path
from unittest.mock import Mock, patch, mock_open
from io import BytesIO

from app.client import download_file, _get_endpoint_from_settings


class TestEndpointConfiguration:
    """Test that the client uses the correct endpoint."""

    @patch('config_loader.load_settings')
    def test_get_endpoint_from_settings_uses_configured_value(self, mock_load_settings):
        """Verify that the endpoint is loaded from settings."""
        mock_load_settings.return_value = {
            "file_content_endpoint": "https://api.example.com/v1/files/{file_id}/content"
        }
        
        endpoint = _get_endpoint_from_settings()
        
        assert endpoint == "https://api.example.com/v1/files/{file_id}/content"
        assert "/content" in endpoint
        assert "/retrieve_content" not in endpoint

    @patch('config_loader.load_settings')
    def test_get_endpoint_from_settings_fallback(self, mock_load_settings):
        """Verify that a default endpoint is used when settings are missing."""
        mock_load_settings.return_value = {}
        
        endpoint = _get_endpoint_from_settings()
        
        assert "{file_id}" in endpoint
        assert "/content" in endpoint


class TestBinaryResponseHandling:
    """Test that the client correctly handles binary responses."""

    @patch('urllib.request.urlopen')
    @patch('app.client._get_endpoint_from_settings')
    def test_download_text_file_as_binary(self, mock_get_endpoint, mock_urlopen):
        """Verify that text files are downloaded as binary (no encoding issues)."""
        mock_get_endpoint.return_value = "https://api.example.com/v1/files/{file_id}/content"
        
        # Mock response with text content
        text_content = "Hello, World!\nThis is a test file."
        mock_response = Mock()
        mock_response.read.return_value = text_content.encode('utf-8')
        mock_response.__enter__ = Mock(return_value=mock_response)
        mock_response.__exit__ = Mock(return_value=False)
        mock_urlopen.return_value = mock_response
        
        # Use temporary file
        import tempfile
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            tmp_path = tmp.name
        
        try:
            download_file("test123", tmp_path)
            
            # Verify file was written as bytes
            with open(tmp_path, 'rb') as f:
                content = f.read()
            
            assert content == text_content.encode('utf-8')
        finally:
            Path(tmp_path).unlink(missing_ok=True)

    @patch('urllib.request.urlopen')
    @patch('app.client._get_endpoint_from_settings')
    def test_download_binary_file(self, mock_get_endpoint, mock_urlopen):
        """Verify that binary files (images, PDFs, etc.) are handled correctly."""
        mock_get_endpoint.return_value = "https://api.example.com/v1/files/{file_id}/content"
        
        # Mock response with binary content (simulating a small PNG header)
        binary_content = b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00'
        mock_response = Mock()
        mock_response.read.return_value = binary_content
        mock_response.__enter__ = Mock(return_value=mock_response)
        mock_response.__exit__ = Mock(return_value=False)
        mock_urlopen.return_value = mock_response
        
        # Use temporary file
        import tempfile
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            tmp_path = tmp.name
        
        try:
            download_file("binary123", tmp_path)
            
            # Verify binary content was preserved
            with open(tmp_path, 'rb') as f:
                content = f.read()
            
            assert content == binary_content
            assert content.startswith(b'\x89PNG')
        finally:
            Path(tmp_path).unlink(missing_ok=True)

    @patch('urllib.request.urlopen')
    @patch('app.client._get_endpoint_from_settings')
    def test_no_json_parsing(self, mock_get_endpoint, mock_urlopen):
        """Verify that responses are NOT parsed as JSON."""
        mock_get_endpoint.return_value = "https://api.example.com/v1/files/{file_id}/content"
        
        # Mock response that looks like JSON but should be treated as raw bytes
        json_like_content = b'{"content": "test data"}'
        mock_response = Mock()
        mock_response.read.return_value = json_like_content
        mock_response.__enter__ = Mock(return_value=mock_response)
        mock_response.__exit__ = Mock(return_value=False)
        mock_urlopen.return_value = mock_response
        
        # Use temporary file
        import tempfile
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            tmp_path = tmp.name
        
        try:
            download_file("json123", tmp_path)
            
            # Verify the JSON was written as-is, not parsed
            with open(tmp_path, 'rb') as f:
                content = f.read()
            
            assert content == json_like_content
        finally:
            Path(tmp_path).unlink(missing_ok=True)


class TestErrorHandling:
    """Test that HTTP errors are properly propagated."""

    @patch('urllib.request.urlopen')
    @patch('app.client._get_endpoint_from_settings')
    def test_404_error_propagated(self, mock_get_endpoint, mock_urlopen):
        """Verify that 404 errors are raised."""
        mock_get_endpoint.return_value = "https://api.example.com/v1/files/{file_id}/content"
        
        # Mock 404 error
        mock_urlopen.side_effect = urllib.error.HTTPError(
            url="https://api.example.com/v1/files/missing/content",
            code=404,
            msg="Not Found",
            hdrs={},
            fp=None
        )
        
        with pytest.raises(urllib.error.HTTPError) as exc_info:
            download_file("missing", "/tmp/test.txt")
        
        assert exc_info.value.code == 404

    @patch('urllib.request.urlopen')
    @patch('app.client._get_endpoint_from_settings')
    def test_500_error_propagated(self, mock_get_endpoint, mock_urlopen):
        """Verify that 500 errors are raised."""
        mock_get_endpoint.return_value = "https://api.example.com/v1/files/{file_id}/content"
        
        # Mock 500 error
        mock_urlopen.side_effect = urllib.error.HTTPError(
            url="https://api.example.com/v1/files/error/content",
            code=500,
            msg="Internal Server Error",
            hdrs={},
            fp=None
        )
        
        with pytest.raises(urllib.error.HTTPError) as exc_info:
            download_file("error", "/tmp/test.txt")
        
        assert exc_info.value.code == 500

    @patch('urllib.request.urlopen')
    @patch('app.client._get_endpoint_from_settings')
    def test_403_error_propagated(self, mock_get_endpoint, mock_urlopen):
        """Verify that 403 Forbidden errors are raised."""
        mock_get_endpoint.return_value = "https://api.example.com/v1/files/{file_id}/content"
        
        # Mock 403 error
        mock_urlopen.side_effect = urllib.error.HTTPError(
            url="https://api.example.com/v1/files/forbidden/content",
            code=403,
            msg="Forbidden",
            hdrs={},
            fp=None
        )
        
        with pytest.raises(urllib.error.HTTPError) as exc_info:
            download_file("forbidden", "/tmp/test.txt")
        
        assert exc_info.value.code == 403

    @patch('urllib.request.urlopen')
    @patch('app.client._get_endpoint_from_settings')
    def test_network_error_propagated(self, mock_get_endpoint, mock_urlopen):
        """Verify that network errors (URLError) are raised."""
        mock_get_endpoint.return_value = "https://api.example.com/v1/files/{file_id}/content"
        
        # Mock network error
        mock_urlopen.side_effect = urllib.error.URLError("Network unreachable")
        
        with pytest.raises(urllib.error.URLError):
            download_file("test", "/tmp/test.txt")


class TestRequestConstruction:
    """Test that HTTP requests are constructed correctly."""

    @patch('urllib.request.urlopen')
    @patch('app.client._get_endpoint_from_settings')
    def test_correct_url_construction(self, mock_get_endpoint, mock_urlopen):
        """Verify that the URL is constructed with the correct endpoint and file_id."""
        mock_get_endpoint.return_value = "https://api.example.com/v1/files/{file_id}/content"
        
        mock_response = Mock()
        mock_response.read.return_value = b"test content"
        mock_response.__enter__ = Mock(return_value=mock_response)
        mock_response.__exit__ = Mock(return_value=False)
        mock_urlopen.return_value = mock_response
        
        import tempfile
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            tmp_path = tmp.name
        
        try:
            download_file("abc123", tmp_path)
            
            # Verify urlopen was called with the correct URL
            assert mock_urlopen.called
            request = mock_urlopen.call_args[0][0]
            assert "abc123" in request.full_url
            assert "/content" in request.full_url
            assert "/retrieve_content" not in request.full_url
        finally:
            Path(tmp_path).unlink(missing_ok=True)

    @patch('urllib.request.urlopen')
    @patch('app.client._get_endpoint_from_settings')
    def test_authorization_header_added_when_token_provided(self, mock_get_endpoint, mock_urlopen):
        """Verify that the Authorization header is added when a token is provided."""
        mock_get_endpoint.return_value = "https://api.example.com/v1/files/{file_id}/content"
        
        mock_response = Mock()
        mock_response.read.return_value = b"test content"
        mock_response.__enter__ = Mock(return_value=mock_response)
        mock_response.__exit__ = Mock(return_value=False)
        mock_urlopen.return_value = mock_response
        
        import tempfile
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            tmp_path = tmp.name
        
        try:
            download_file("test123", tmp_path, token="secret_token_123")
            
            # Verify Authorization header was added
            request = mock_urlopen.call_args[0][0]
            assert request.has_header("Authorization")
            assert request.get_header("Authorization") == "Bearer secret_token_123"
        finally:
            Path(tmp_path).unlink(missing_ok=True)

    @patch('urllib.request.urlopen')
    @patch('app.client._get_endpoint_from_settings')
    def test_no_authorization_header_when_token_not_provided(self, mock_get_endpoint, mock_urlopen):
        """Verify that no Authorization header is added when token is None."""
        mock_get_endpoint.return_value = "https://api.example.com/v1/files/{file_id}/content"
        
        mock_response = Mock()
        mock_response.read.return_value = b"test content"
        mock_response.__enter__ = Mock(return_value=mock_response)
        mock_response.__exit__ = Mock(return_value=False)
        mock_urlopen.return_value = mock_response
        
        import tempfile
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            tmp_path = tmp.name
        
        try:
            download_file("test123", tmp_path)
            
            # Verify no Authorization header
            request = mock_urlopen.call_args[0][0]
            assert not request.has_header("Authorization")
        finally:
            Path(tmp_path).unlink(missing_ok=True)


class TestFileWriting:
    """Test that downloaded content is written correctly to files."""

    @patch('urllib.request.urlopen')
    @patch('app.client._get_endpoint_from_settings')
    def test_creates_parent_directories_if_needed(self, mock_get_endpoint, mock_urlopen):
        """Verify that parent directories are created if they don't exist."""
        mock_get_endpoint.return_value = "https://api.example.com/v1/files/{file_id}/content"
        
        mock_response = Mock()
        mock_response.read.return_value = b"test content"
        mock_response.__enter__ = Mock(return_value=mock_response)
        mock_response.__exit__ = Mock(return_value=False)
        mock_urlopen.return_value = mock_response
        
        import tempfile
        import os
        temp_dir = tempfile.mkdtemp()
        nested_path = os.path.join(temp_dir, "sub1", "sub2", "test.txt")
        
        try:
            # Parent directories don't exist yet
            assert not os.path.exists(os.path.dirname(nested_path))
            
            download_file("test123", nested_path)
            
            # File should be created
            assert os.path.exists(nested_path)
            with open(nested_path, 'rb') as f:
                assert f.read() == b"test content"
        finally:
            import shutil
            shutil.rmtree(temp_dir, ignore_errors=True)

    @patch('urllib.request.urlopen')
    @patch('app.client._get_endpoint_from_settings')
    def test_overwrites_existing_file(self, mock_get_endpoint, mock_urlopen):
        """Verify that existing files are overwritten."""
        mock_get_endpoint.return_value = "https://api.example.com/v1/files/{file_id}/content"
        
        mock_response = Mock()
        mock_response.read.return_value = b"new content"
        mock_response.__enter__ = Mock(return_value=mock_response)
        mock_response.__exit__ = Mock(return_value=False)
        mock_urlopen.return_value = mock_response
        
        import tempfile
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            tmp_path = tmp.name
            tmp.write(b"old content")
        
        try:
            download_file("test123", tmp_path)
            
            # File should contain new content
            with open(tmp_path, 'rb') as f:
                assert f.read() == b"new content"
        finally:
            Path(tmp_path).unlink(missing_ok=True)
