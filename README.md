# File Download Client

A Python CLI-style client for downloading file contents from a backend service.

## API Change Summary

The backend API has been updated:

| Aspect | Old (Legacy) | New (Current) |
|--------|--------------|---------------|
| Endpoint | `GET /v1/files/{file_id}/retrieve_content` | `GET /v1/files/{file_id}/content` |
| Response Format | JSON: `{"content": "...text..."}` | Raw binary bytes |
| Content-Type | `application/json` | Varies (e.g., `application/octet-stream`, `text/plain`, `image/png`) |

## Client Adaptation

The client (`app/client.py`) was updated to handle the new API contract:

1. **Endpoint Change**: The `file_content_endpoint` in `config/settings.json` now points to `/v1/files/{file_id}/content` instead of `/retrieve_content`.

2. **Binary Response Handling**: The client now:
   - Reads the response as raw bytes (`resp.read()` without decoding)
   - Writes bytes directly to the output file using `Path.write_bytes()`
   - No longer attempts JSON parsing

3. **Error Handling**: HTTP errors (non-2xx responses) now properly propagate as `urllib.error.HTTPError` exceptions instead of being silently handled.

## Usage

### Download a file

```bash
python scripts/download_file.py <file_id> <output_path> [--token <auth_token>]
```

### Programmatic usage

```python
from app.client import download_file

# Download without authentication
download_file("file-123", "/path/to/output.bin")

# Download with authentication token
download_file("file-123", "/path/to/output.bin", token="your-bearer-token")
```

## Running Tests

Run all tests from the project root:

```bash
python run_tests.py
```

The test runner:
- Uses `pytest` if available
- Falls back to `unittest` if pytest is not installed
- Exit code `0` = all tests passed
- Exit code `non-zero` = one or more tests failed

## Project Structure

```
├── app/
│   ├── __init__.py
│   └── client.py          # Main download_file function
├── config/
│   └── settings.json      # Endpoint configuration
├── scripts/
│   ├── download_file.py   # CLI wrapper
│   └── debug_run.py       # Ad-hoc testing script
├── tests/
│   ├── __init__.py
│   ├── README.md
│   └── test_client.py     # Unit tests
├── config_loader.py       # Configuration utility
├── run_tests.py           # Unified test runner
└── README.md              # This file
```

## Requirements

- Python 3.8+
- `pytest` (optional, recommended for testing)

## Error Handling

The client raises standard urllib exceptions:

- `urllib.error.HTTPError`: For non-2xx HTTP responses (404, 401, 500, etc.)
- `urllib.error.URLError`: For network-level errors
