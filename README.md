# File download client maintenance task

## API change summary
- Old: GET /v1/files/{file_id}/retrieve_content returned JSON { "content": "..." }
- New: GET /v1/files/{file_id}/content returns raw bytes with appropriate Content-Type

## Client updates
- Endpoint now reads `file_content_endpoint` pointing at `/v1/files/{file_id}/content`
- Response bytes are written directly to disk; no JSON parsing
- HTTP errors from `urllib` bubble up so callers see non-2xx failures

## How to run tests
- From the repo root: `python run_tests.py`
- The runner prefers pytest; if pytest is unavailable it falls back to unittest discovery
