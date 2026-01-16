# File Download Client - API Compatibility Update

## Overview

This repository contains a Python CLI client for downloading file contents from a backend service. The client has been updated to work with the new API endpoint and response format.

## API Change Summary

The backend API evolved, requiring client-side updates:

### Old API (Legacy)
- **Endpoint**: `GET /v1/files/{file_id}/retrieve_content`
- **Response Format**: JSON with wrapped content
  ```json
  {
    "content": "file content as text..."
  }
  ```
- **Limitations**: 
  - Only supported text files effectively
  - Binary files would be corrupted by text encoding
  - Extra parsing overhead

### New API (Current)
- **Endpoint**: `GET /v1/files/{file_id}/content`
- **Response Format**: Raw binary content (file payload)
- **Content-Type**: Varies based on file type (e.g., `application/octet-stream`, `text/plain`, `image/png`)
- **Benefits**:
  - Supports all file types (text, binary, images, PDFs, etc.)
  - No encoding/decoding overhead
  - Direct byte-to-byte transfer

## What Changed

### 1. Endpoint Update
- Updated `config/settings.json` to use the new endpoint path
- Changed from `/retrieve_content` to `/content`

### 2. Response Handling
- **Removed**: JSON parsing of responses
- **Added**: Direct binary content handling
- Files are now written using `Path.write_bytes()` instead of `Path.write_text()`

### 3. Error Handling
- HTTP errors (404, 500, 403, etc.) are now properly propagated as `urllib.error.HTTPError`
- Network errors are propagated as `urllib.error.URLError`
- No silent failures or fallbacks

### 4. Compatibility Strategy
- Maintained the same public API: `download_file(file_id: str, out_path: str, *, token: Optional[str] = None) -> None`
- Existing scripts and callers don't need changes
- Binary handling ensures all file types work correctly

## Project Structure

```
.
├── app/
│   ├── __init__.py
│   └── client.py              # Updated download client
├── config/
│   └── settings.json          # Updated endpoint configuration
├── scripts/
│   ├── download_file.py       # CLI wrapper (unchanged)
│   └── debug_run.py           # Manual test script
├── tests/
│   ├── __init__.py
│   ├── README.md
│   └── test_client.py         # Comprehensive test suite
├── config_loader.py           # Configuration loader utility
├── run_tests.py               # Unified test runner
└── README.md                  # This file
```

## Running Tests

### Prerequisites
- Python 3.8 or higher
- pytest (optional but recommended)

To install pytest:
```powershell
python -m pip install pytest
```

### Running All Tests

From the project root directory, run:

```powershell
python run_tests.py
```

The test runner will:
1. Try to use pytest if available (preferred)
2. Fall back to unittest if pytest is not installed
3. Exit with code 0 if all tests pass, non-zero otherwise

### What's Tested

The test suite (`tests/test_client.py`) covers:

1. **Endpoint Configuration**
   - Correct endpoint path is loaded from settings
   - Proper fallback behavior

2. **Binary Response Handling**
   - Text files downloaded correctly as binary
   - Binary files (images, PDFs) preserved without corruption
   - No JSON parsing attempted on responses

3. **Error Propagation**
   - 404 Not Found errors raised properly
   - 500 Internal Server errors raised properly
   - 403 Forbidden errors raised properly
   - Network errors (URLError) raised properly

4. **Request Construction**
   - Correct URL built with file_id
   - Authorization header added when token provided
   - No Authorization header when token is None

5. **File Writing**
   - Parent directories created if needed
   - Existing files overwritten correctly

## Usage Examples

### Command Line

```powershell
# Download a file
python scripts/download_file.py file123 output.txt

# Download with authentication token
python scripts/download_file.py file456 output.pdf --token "your-token-here"
```

### Programmatic

```python
from app.client import download_file

# Download a file
download_file("file123", "output.txt")

# Download with authentication
download_file("file456", "output.pdf", token="your-token-here")
```

## Requirements

- Python 3.8+
- Standard library only (no external dependencies for the client)
- pytest (optional, for running tests)

## Error Handling

The client now properly raises exceptions for error conditions:

- `urllib.error.HTTPError`: For non-2xx HTTP responses (404, 500, 403, etc.)
- `urllib.error.URLError`: For network/connection errors

Example:
```python
import urllib.error
from app.client import download_file

try:
    download_file("missing-file", "output.txt")
except urllib.error.HTTPError as e:
    if e.code == 404:
        print("File not found")
    elif e.code == 403:
        print("Access denied")
    else:
        print(f"HTTP error: {e.code}")
except urllib.error.URLError as e:
    print(f"Network error: {e.reason}")
```

## Migration Notes

If you have existing code using the old client:

1. **No code changes needed** - The public API (`download_file` function signature) remains the same
2. **Binary files now work** - Previously, binary files might have been corrupted; they now download correctly
3. **Better error handling** - Errors are now properly raised instead of being silently swallowed

## Support

For issues or questions, please refer to the test suite in `tests/test_client.py` for usage examples and expected behavior.
