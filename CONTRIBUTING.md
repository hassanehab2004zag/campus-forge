# Contributing

Issues and pull requests are welcome. Please:

1. Keep the mock backend the default for tests; never require real devices in CI.
2. Run `ruff check src tests`, `mypy src` and `pytest --cov=src/campus_forge` before pushing.
3. Keep secrets out of the intent file - always reference environment variables.
