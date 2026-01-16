# API Difference Summary

## Backend File Download API Changes

This document summarizes the breaking changes in the backend file download API that required client-side compatibility updates.

## Change Overview

| Aspect | Old API | New API |
|--------|---------|---------|
| **Endpoint Path** | `/v1/files/{file_id}/retrieve_content` | `/v1/files/{file_id}/content` |
| **HTTP Method** | GET | GET (unchanged) |
| **Response Format** | JSON | Raw binary |
| **Response Body** | `{"content": "..."}` | Raw file bytes |
| **Content-Type** | `application/json` | Varies (e.g., `application/octet-stream`, `text/plain`, `image/png`) |

## Detailed Comparison

### Old API Behavior

```
Request:
  GET /v1/files/{file_id}/retrieve_content
  Authorization: Bearer <token>

Response (200 OK):
  Content-Type: application/json
  
  {
    "content": "This is the file content as a string..."
  }
```

**Limitations:**
- Only worked well for text files
- Binary files would be base64-encoded or corrupted
- Extra parsing overhead
- Response size larger due to JSON wrapping

### New API Behavior

```
Request:
  GET /v1/files/{file_id}/content
  Authorization: Bearer <token>

Response (200 OK):
  Content-Type: application/octet-stream (or appropriate type)
  
  <raw file bytes>
```

**Benefits:**
- Supports all file types (text, binary, images, PDFs, archives, etc.)
- No encoding/decoding overhead
- Direct byte-for-byte transfer
- Smaller response size (no JSON wrapper)
- Content-Type header indicates actual file type

## Client-Side Impact

### Required Changes

1. **Endpoint Path**
   - Update from `/retrieve_content` to `/content`
   - Configuration file (`config/settings.json`) updated

2. **Response Parsing**
   - Remove JSON parsing (`json.loads()`)
   - Read response as raw bytes (`response.read()`)
   - Write directly to file using binary mode

3. **File Writing**
   - Change from `Path.write_text()` to `Path.write_bytes()`
   - No UTF-8 encoding/decoding

4. **Error Handling**
   - Ensure HTTP errors (4xx, 5xx) are properly raised
   - Remove silent fallback behavior

### Code Comparison

**Old Client Code:**
```python
# Make request
with urllib.request.urlopen(request) as resp:
    # Parse as JSON
    data = resp.read().decode("utf-8")
    payload = json.loads(data)

# Extract content field
content = payload.get("content", "")

# Write as text
Path(out_path).write_text(content, encoding="utf-8")
```

**New Client Code:**
```python
# Make request
with urllib.request.urlopen(request) as resp:
    # Read raw bytes
    content = resp.read()

# Write binary content
Path(out_path).write_bytes(content)
```

## Compatibility Notes

### No Backward Compatibility

The new API does **not** provide backward compatibility with the old endpoint:
- Old endpoint `/retrieve_content` is no longer available
- No server-side adapter or compatibility layer
- Clients must update to use the new endpoint

### Breaking Change Characteristics

This is a **breaking change** because:
1. Endpoint path changed
2. Response format changed (JSON → binary)
3. No deprecation period with dual support
4. Existing clients fail immediately

### Migration Strategy

For clients using the old API:
1. Update endpoint configuration to new path
2. Remove JSON parsing logic
3. Handle responses as binary
4. Update file writing to binary mode
5. Test with both text and binary files

## Error Responses

Error responses remain consistent between old and new API:

```
404 Not Found - File does not exist
403 Forbidden - Insufficient permissions
401 Unauthorized - Invalid or missing token
500 Internal Server Error - Backend error
```

Error responses may still be JSON for consistency, but success responses are always raw binary in the new API.

## Testing Considerations

When testing the updated client:
1. ✅ Test with text files (UTF-8, ASCII)
2. ✅ Test with binary files (images, PDFs)
3. ✅ Test error conditions (404, 403, 500)
4. ✅ Test with and without authentication tokens
5. ✅ Verify no JSON parsing on responses
6. ✅ Verify correct endpoint path usage

## Timeline

- **Old API**: Originally deployed, used until January 2026
- **New API**: Deployed January 2026
- **Client Update**: January 16, 2026
- **Deprecation**: Old endpoint removed (no overlap period)
