#!/usr/bin/env python
"""Unified test runner for the file download client.

This script discovers and runs all tests under the tests/ directory.
It prefers pytest if available, falling back to unittest otherwise.

Usage:
    python run_tests.py

Exit codes:
    0 - All tests passed
    Non-zero - One or more tests failed
"""

import sys
from pathlib import Path


def run_with_pytest():
    """Run tests using pytest."""
    import pytest
    
    # Get the tests directory path
    tests_dir = Path(__file__).resolve().parent / "tests"
    
    # Run pytest with the tests directory
    exit_code = pytest.main([str(tests_dir), "-v"])
    return exit_code


def run_with_unittest():
    """Run tests using unittest as fallback."""
    import unittest
    
    # Get the project root (where this script is)
    project_root = Path(__file__).resolve().parent
    
    # Add project root to path for imports
    if str(project_root) not in sys.path:
        sys.path.insert(0, str(project_root))
    
    # Discover and run tests
    loader = unittest.TestLoader()
    suite = loader.discover(
        start_dir=str(project_root / "tests"),
        pattern="test_*.py",
        top_level_dir=str(project_root)
    )
    
    # Run with verbosity
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Return 0 if successful, 1 otherwise
    return 0 if result.wasSuccessful() else 1


def main():
    """Main entry point - try pytest first, fall back to unittest."""
    # Ensure project root is in path
    project_root = Path(__file__).resolve().parent
    if str(project_root) not in sys.path:
        sys.path.insert(0, str(project_root))
    
    try:
        import pytest
        exit_code = run_with_pytest()
    except ImportError:
        # pytest not available, use unittest
        exit_code = run_with_unittest()
    
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
