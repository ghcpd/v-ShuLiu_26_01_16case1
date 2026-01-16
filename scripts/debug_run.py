"""Ad-hoc debug script for manual testing.

This is not a formal test. It exists to show how engineers have been
interacting with the client in practice (updated API: `/content` returns raw bytes).
"""

from pathlib import Path

from app.client import download_file


if __name__ == "__main__":  # pragma: no cover - manual debug only
    file_id = "example-id"
    out_path = Path("debug_output.txt")
    download_file(file_id, str(out_path))
    print(f"Downloaded file to {out_path.resolve()}")
