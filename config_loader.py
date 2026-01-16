"""Utility for loading configuration for the API change task.

This is a tiny helper used by `app.client`. It reads `config/settings.json`
from the task root directory.

The implementation is intentionally minimal and can be refactored by the
solving model if needed.
"""

import json
from pathlib import Path
from typing import Any, Dict


def load_settings() -> Dict[str, Any]:
    """Load settings from `config/settings.json`.

    If the file is missing or invalid, a small default is returned that
    points to the current file content endpoint.
    """

    config_path = Path(__file__).resolve().parent / "config" / "settings.json"

    try:
        with config_path.open("r", encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {
            "file_content_endpoint": "https://api.example.com/v1/files/{file_id}/content",
        }
