"""Legacy file download client.

This module currently uses an outdated HTTP endpoint and assumes
that the server returns JSON with a `content` field. The task
prompt describes how the backend has changed.

Your job (as the solving model) will be to update this client to
match the new API contract, add tests, and provide a unified test
runner. Do NOT fix this file now; it is deliberately imperfect.
"""

from pathlib import Path
from typing import Optional
import json
import urllib.request

from ..config_loader import load_settings  # type: ignore[import]


def _get_endpoint_from_settings() -> str:
    """Return the file content endpoint from settings.json.

    For now, this simply reads a hard-coded key. The current value is
    expected to point to an outdated endpoint like
    `/v1/files/{file_id}/retrieve_content`.
    """

    settings = load_settings()
    endpoint = settings.get("file_content_endpoint")
    if not endpoint:
        # Extremely naive default, intentionally brittle
        return "https://api.example.com/v1/files/{file_id}/retrieve_content"
    return str(endpoint)


def download_file(file_id: str, out_path: str, *, token: Optional[str] = None) -> None:
    """Download a file by ID and write its content to ``out_path``.

    Current (buggy) behavior:
    - Builds a URL using an outdated endpoint pattern.
    - Issues a GET request and assumes the response body is JSON
      with a `content` field containing text.
    - Writes the decoded text to the target file.

    The backend has since changed to return raw bytes from a different
    path, but this implementation has not been updated yet.
    """

    endpoint_template = _get_endpoint_from_settings()
    url = endpoint_template.replace("{file_id}", file_id)

    request = urllib.request.Request(url)
    if token:
        request.add_header("Authorization", f"Bearer {token}")

    with urllib.request.urlopen(request) as resp:  # nosec: B310 - intentionally simple
        # BUG: assumes JSON response with a `content` field.
        data = resp.read().decode("utf-8")
        try:
            payload = json.loads(data)
        except json.JSONDecodeError:
            # Silent fallback that just writes decoded text; this is
            # part of the intentional bad behavior.
            payload = {"content": data}

    content = payload.get("content", "")
    Path(out_path).write_text(content, encoding="utf-8")
