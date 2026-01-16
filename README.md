# Legacy File Download Client – API Compatibility Update

## What changed (backend API)

| Aspect            | Legacy                          | Current                         |
|-------------------|----------------------------------|----------------------------------|
| Endpoint path     | `GET /v1/files/{file_id}/retrieve_content` | `GET /v1/files/{file_id}/content` |
| Response body     | JSON: `{ "content": "...text..." }`     | **Raw bytes** (binary payload)   |
| Content handling  | Treated as text / decoded JSON   | Write bytes as-is               |
| Error handling    | Inconsistent / sometimes silent  | Propagate HTTP errors           |

## How the client was adapted

- **Endpoint**: `app.client.download_file` now uses the `/content` path (from `config/settings.json` or built-in default).
- **Binary-safe**: Responses are treated as raw bytes; the payload is written directly via `Path.write_bytes`.
- **Error propagation**: Non-2xx responses raised by `urllib.request.urlopen` surface as `urllib.error.HTTPError` (no swallowing).
- **Config fallback**: `config_loader.load_settings` defaults to the new `/content` endpoint when config is missing/invalid.

## Running tests

From the repository root (`TASK_ROOT/`):

```bash
python run_tests.py
```

The runner prefers `pytest` if installed; otherwise it falls back to `unittest` discovery under `tests/`.

## Files of interest

- `app/client.py` — binary-safe download client using updated endpoint
- `config/settings.json` — configurable endpoint template with `{file_id}` placeholder
- `config_loader.py` — loads settings; defaults align with new API
- `run_tests.py` — unified test runner (pytest-first, unittest fallback)
- `tests/test_client.py` — endpoint usage, binary handling, error propagation tests (mocked HTTP)
- `tests/test_config_loader.py` — config fallback defaults tests
