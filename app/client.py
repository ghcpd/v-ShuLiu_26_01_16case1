"""File download client for the updated API.

This module has been updated to work with the new backend API that returns
raw binary content instead of JSON-wrapped text.

Changes from the legacy version:
- Updated endpoint path from `/v1/files/{file_id}/retrieve_content`
  to `/v1/files/{file_id}/content`
- Now handles binary responses directly instead of parsing JSON
- Properly propagates HTTP errors instead of silently failing
"""

from pathlib import Path
from typing import Optional
import urllib.request
import urllib.error

import config_loader


def _get_endpoint_from_settings() -> str:
    """Return the file content endpoint from settings.json.

    Returns the configured endpoint URL template for downloading file content.
    The endpoint should contain a `{file_id}` placeholder.
    """
    settings = config_loader.load_settings()
    endpoint = settings.get("file_content_endpoint")
    if not endpoint:
        # Default to the new endpoint if not configured
        return "https://api.example.com/v1/files/{file_id}/content"
    return str(endpoint)


def download_file(file_id: str, out_path: str, *, token: Optional[str] = None) -> None:
    """Download a file by ID and write its content to ``out_path``.

    Updated behavior:
    - Uses the new endpoint path `/v1/files/{file_id}/content`
    - Handles raw binary responses (no JSON parsing)
    - Writes bytes directly to the output file
    - Propagates HTTP errors for non-2xx responses

    Args:
        file_id: The unique identifier for the file to download
        out_path: Path where the downloaded file should be written
        token: Optional bearer token for authentication

    Raises:
        urllib.error.HTTPError: For non-2xx HTTP responses
        urllib.error.URLError: For network/connection errors
    """
    endpoint_template = _get_endpoint_from_settings()
    url = endpoint_template.replace("{file_id}", file_id)

    request = urllib.request.Request(url)
    if token:
        request.add_header("Authorization", f"Bearer {token}")

    # Open the URL and handle errors properly
    with urllib.request.urlopen(request) as resp:  # nosec: B310 - intentionally simple
        # Read raw binary content from the response
        content = resp.read()

    # Write binary content directly to the output file
    # Ensure parent directories exist
    out_file = Path(out_path)
    out_file.parent.mkdir(parents=True, exist_ok=True)
    out_file.write_bytes(content)
