This `tests/` directory now contains automated tests for the updated download client.

Covered scenarios:

- **Endpoint usage**: `download_file` uses `/v1/files/{file_id}/content` (mocked HTTP)
- **Binary handling**: raw bytes are written without JSON parsing or decoding
- **Error propagation**: `urllib.error.HTTPError` bubbles up on non-2xx responses
- **Config defaults**: `config_loader.load_settings` falls back to the new `/content` endpoint when config is missing/invalid

Run all tests from the repository root:

```bash
python run_tests.py
```
