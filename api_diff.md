# API Diff: File Content Retrieval

| Dimension        | Legacy API                               | New API                                |
|-----------------|-------------------------------------------|-----------------------------------------|
| HTTP Method     | `GET`                                     | `GET`                                   |
| Endpoint        | `/v1/files/{file_id}/retrieve_content`     | `/v1/files/{file_id}/content`           |
| Response Body   | JSON object: `{ "content": "..." }`     | **Raw bytes** (binary payload)          |
| Content-Type    | typically `application/json`               | Reflects file type (e.g., `application/octet-stream`, `text/plain`, `image/png`)
| Client handling | Parse JSON, decode text, write string      | Read bytes, write bytes as-is           |
| Error handling  | Sometimes swallowed / inconsistent         | Propagate `HTTPError` for non-2xx       |

## Client adjustments

- Endpoint template updated in `config/settings.json` and defaults
- `app.client.download_file` reads `resp.read()` bytes and writes via `Path.write_bytes`
- No JSON parsing or text decoding; supports arbitrary binary content
- Relies on `urllib.request.urlopen` to raise `HTTPError` for non-2xx responses
