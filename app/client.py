"""File download client.

This module provides functionality for downloading file contents from
a backend service. It uses the new API endpoint that returns raw bytes
instead of the legacy JSON-wrapped content.

API Change Summary:
- Old endpoint: GET /v1/files/{file_id}/retrieve_content (JSON response)
- New endpoint: GET /v1/files/{file_id}/content (raw binary response)
"""

from pathlib import Path
from typing import Optional
import urllib.request
import urllib.error

# Support both package and direct import patterns
try:
    from config_loader import load_settings
except ImportError:
    from ..config_loader import load_settings  # type: ignore[import]


def _get_endpoint_from_settings() -> str:
    """Return the file content endpoint from settings.json.

    Returns the endpoint template with a {file_id} placeholder.
    The current endpoint is `/v1/files/{file_id}/content` which returns
    raw binary data.
    """
    settings = load_settings()
    endpoint = settings.get("file_content_endpoint")
    if not endpoint:
        # Default to the new endpoint pattern
        return "https://api.example.com/v1/files/{file_id}/content"
    return str(endpoint)


def download_file(file_id: str, out_path: str, *, token: Optional[str] = None) -> None:
    """Download a file by ID and write its content to ``out_path``.

    This function:
    - Builds a URL using the new endpoint pattern (/v1/files/{file_id}/content)
    - Issues a GET request and reads the response as raw bytes
    - Writes the bytes directly to the target file (binary mode)
    - Raises urllib.error.HTTPError for non-2xx responses

    Args:
        file_id: The unique identifier of the file to download.
        out_path: The filesystem path where the file will be written.
        token: Optional bearer token for authentication.

    Raises:
        urllib.error.HTTPError: If the server returns a non-2xx status code.
        urllib.error.URLError: If there's a network-level error.
    """
    endpoint_template = _get_endpoint_from_settings()
    url = endpoint_template.replace("{file_id}", file_id)

    request = urllib.request.Request(url)
    if token:
        request.add_header("Authorization", f"Bearer {token}")

    # Let HTTPError propagate for non-2xx responses
    with urllib.request.urlopen(request) as resp:
        # Read raw bytes from response (no JSON parsing)
        data = resp.read()

    # Write binary data directly to file
    Path(out_path).write_bytes(data)
