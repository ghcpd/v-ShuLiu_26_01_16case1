"""Unified test runner for the file download client task.

- Prefers pytest when available
- Falls back to unittest discovery otherwise
"""

import importlib.util
import sys
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))


def main() -> None:
    tests_path = ROOT / "tests"

    if importlib.util.find_spec("pytest"):
        import pytest

        exit_code = pytest.main([str(tests_path)])
        raise SystemExit(exit_code)

    suite = unittest.defaultTestLoader.discover(str(tests_path))
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    raise SystemExit(0 if result.wasSuccessful() else 1)


if __name__ == "__main__":
    main()
