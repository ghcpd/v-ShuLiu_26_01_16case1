This `tests/` directory is intentionally mostly empty in the baseline.

As the solving model, you are expected to add tests here that cover:

- Successful downloads using the updated endpoint
- Correct handling of binary vs JSON responses
- Proper propagation of non-2xx HTTP errors

Tests must be runnable via a unified test entry script at the task root
(e.g. `python run_tests.py`), as described in the task prompt.
