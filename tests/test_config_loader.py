import json
from unittest import TestCase, mock

import config_loader


class ConfigLoaderTests(TestCase):
    def test_missing_config_file_returns_new_content_endpoint_default(self):
        expected = "https://api.example.com/v1/files/{file_id}/content"

        with mock.patch.object(config_loader.Path, "open", side_effect=FileNotFoundError()):
            settings = config_loader.load_settings()
        self.assertEqual(settings.get("file_content_endpoint"), expected)

    def test_invalid_json_returns_new_content_endpoint_default(self):
        expected = "https://api.example.com/v1/files/{file_id}/content"

        # Patch json.load to simulate malformed JSON
        with mock.patch.object(config_loader.Path, "open") as mock_open:
            mock_open.return_value.__enter__.return_value = mock.MagicMock()
            with mock.patch.object(config_loader.json, "load", side_effect=json.JSONDecodeError("bad", doc="{}", pos=0)):
                settings = config_loader.load_settings()
        self.assertEqual(settings.get("file_content_endpoint"), expected)
