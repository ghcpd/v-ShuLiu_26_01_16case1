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

    If the file is missing or invalid, a very small default is returned.
    This default is intentionally tied to the outdated endpoint.
    """

    config_path = Path(__file__).resolve().parent / "config" / "settings.json"

    try:
        with config_path.open("r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return {
            "file_content_endpoint": "https://api.example.com/v1/files/{file_id}/retrieve_content",
        }
    except json.JSONDecodeError:
        return {
            "file_content_endpoint": "https://api.example.com/v1/files/{file_id}/retrieve_content",
        }
