# API Difference Summary

This document summarizes the breaking changes in the file content retrieval API.

## Endpoint Change

| Version | Endpoint Pattern |
|---------|------------------|
| Old | `GET /v1/files/{file_id}/retrieve_content` |
| New | `GET /v1/files/{file_id}/content` |

## Response Format Change

### Old Response (Legacy)

- **Content-Type**: `application/json`
- **Body**: JSON object with text content wrapped in a `content` field

```json
{
  "content": "The actual file content as a text string..."
}
```

### New Response (Current)

- **Content-Type**: Varies based on file type
  - `application/octet-stream` (binary files)
  - `text/plain` (text files)
  - `image/png`, `image/jpeg`, etc. (images)
  - Other MIME types as appropriate
- **Body**: Raw binary bytes of the file

```
[raw file bytes]
```

## Breaking Changes

1. **Path change**: Clients must update the endpoint URL from `/retrieve_content` to `/content`

2. **No JSON wrapper**: Response body is now raw bytes, not JSON. Clients should:
   - NOT parse the response as JSON
   - NOT extract a `content` field
   - Write raw bytes directly to output

3. **Binary handling**: Files must be written in binary mode to prevent:
   - Encoding/decoding errors
   - Data corruption for non-text files
   - Null byte handling issues

## Migration Checklist

- [x] Update endpoint URL in configuration
- [x] Remove JSON parsing logic
- [x] Use binary file write instead of text write
- [x] Ensure proper error propagation for HTTP errors
- [x] Add tests for binary content handling
