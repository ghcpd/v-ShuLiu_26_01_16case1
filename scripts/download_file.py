"""CLI wrapper for the file download client (updated API).

This script is intentionally simple and slightly under-documented. It is
part of the baseline and may be adjusted by the solving model as needed,
within the constraints of the prompt.
"""

import argparse
from pathlib import Path

from app.client import download_file


def main() -> None:
    parser = argparse.ArgumentParser(description="Download a file by id using the updated client.")
    parser.add_argument("file_id", help="ID of the file to download")
    parser.add_argument("out_path", help="Where to write the downloaded file")
    parser.add_argument("--token", help="Optional bearer token", default=None)

    args = parser.parse_args()

    out_path = Path(args.out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    download_file(args.file_id, str(out_path), token=args.token)


if __name__ == "__main__":  # pragma: no cover - thin wrapper
    main()
