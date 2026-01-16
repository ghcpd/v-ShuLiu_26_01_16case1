"""Unified test runner for the file download client.

This script provides a single entry point for running all tests in the
tests/ directory. It will:

1. Try to use pytest if available (preferred)
2. Fall back to unittest if pytest is not installed
3. Exit with code 0 if all tests pass, non-zero otherwise

Usage:
    python run_tests.py
"""

import sys
import subprocess
from pathlib import Path


def run_with_pytest():
    """Run tests using pytest."""
    print("Running tests with pytest...")
    print("-" * 70)
    
    # Run pytest with the tests directory
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "tests/", "-v"],
        cwd=Path(__file__).parent,
    )
    
    return result.returncode


def run_with_unittest():
    """Run tests using unittest as fallback."""
    print("pytest not available, falling back to unittest...")
    print("-" * 70)
    
    # Run unittest discovery
    result = subprocess.run(
        [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-p", "test_*.py", "-v"],
        cwd=Path(__file__).parent,
    )
    
    return result.returncode


def main():
    """Main entry point for the test runner."""
    # Try pytest first
    try:
        import pytest
        exit_code = run_with_pytest()
    except ImportError:
        # Fall back to unittest
        exit_code = run_with_unittest()
    
    # Exit with the appropriate code
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
