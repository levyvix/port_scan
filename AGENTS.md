# AGENTS.md

## Commands
- **Run**: `python port_scan/port_scan.py` or `uv run python port_scan/port_scan.py`
- **Test**: `pytest`
- **Lint**: `ruff check .`
- **Type check**: `mypy .`
- **Format**: `ruff format .`

## Code Style
- **Imports**: Group stdlib, then third-party, then local
- **Types**: Use type hints for function parameters and return values
- **Naming**: snake_case for functions/variables, PascalCase for classes
- **Error handling**: Use try/except with specific exceptions when possible
- **Context managers**: Use `with` statements for file operations
- **Logging**: Use loguru logger for consistent logging
- **Docstrings**: Add docstrings to public functions

## Project-Specific Patterns
- **Target Input**: The `parse_targets` function expects a file named `ips_formatados.txt` in the root directory, with each line containing an IP/network and port(s) (e.g., `192.168.1.1 80` or `192.168.1.0/24 443-445`).
- **Logging**: `loguru` is used for consistent logging throughout the application.
- **Parallel Processing**: Port scanning is performed in parallel using `multiprocessing.Pool` for efficiency.
- **Reporting**: Two output files are generated: `relatorio_redes.txt` (detailed report by network) and `relatorio_resumido.txt` (summary by network and port count).
- **Network Grouping**: The `generate_network_report` function groups IPs by their `/24` network prefix for reporting purposes.
