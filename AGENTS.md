# AGENTS.md

## Commands
- **Run**: `python port_scan.py` or `uv run python port_scan.py`
- **Test**: No tests configured (consider adding pytest)
- **Lint**: No linter configured (consider adding ruff)
- **Type check**: `mypy .` (mypy cache present)
- **Format**: No formatter configured (consider adding black)

## Code Style
- **Imports**: Group stdlib, then third-party, then local
- **Types**: Use type hints for function parameters and return values
- **Naming**: snake_case for functions/variables, PascalCase for classes
- **Error handling**: Use try/except with specific exceptions when possible
- **Context managers**: Use `with` statements for file operations
- **Logging**: Use loguru logger for consistent logging
- **Docstrings**: Add docstrings to public functions
