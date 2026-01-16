"""Unified test runner for the task.

Running `python run_tests.py` prefers pytest if available and falls back to
`unittest` discovery otherwise. Exit codes reflect test success (0) or failure
(non-zero).
"""

from pathlib import Path
import sys


def _ensure_repo_on_path() -> None:
    root = Path(__file__).resolve().parent
    if str(root) not in sys.path:
        sys.path.insert(0, str(root))


def _run_pytest() -> int:
    import pytest  # type: ignore

    # Let pytest handle discovery under tests/
    return pytest.main(["tests"])  # default verbosity


def _run_unittest() -> int:
    import unittest

    loader = unittest.TestLoader()
    suite = loader.discover("tests")
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    return 0 if result.wasSuccessful() else 1


def main() -> int:
    _ensure_repo_on_path()
    try:
        import pytest  # type: ignore  # noqa: F401
    except ImportError:
        return _run_unittest()
    else:
        return _run_pytest()


if __name__ == "__main__":
    sys.exit(main())
