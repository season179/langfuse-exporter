# LangFuse Trace Export Tool

A Python CLI tool to export traces from LangFuse with environment and date range filtering.

## Quick Start

1. **Install dependencies:**
   ```bash
   uv sync
   ```

2. **Configure credentials:**
   ```bash
   cp .env.example .env
   # Edit .env with your LangFuse API keys
   ```

3. **Export traces:**
   ```bash
   uv run python main.py --env production --from 2025-11-14 --to 2025-11-15
   ```

## Usage

```bash
# Basic export
uv run python main.py --env <environment> --from <YYYY-MM-DD> --to <YYYY-MM-DD>

# Export to CSV
uv run python main.py --env production --from 2025-11-14 --to 2025-11-15 --format csv

# Export to both JSON and CSV
uv run python main.py --env production --from 2025-11-14 --to 2025-11-15 --format both

# Limit number of traces
uv run python main.py --env production --from 2025-11-14 --to 2025-11-15 --limit 1000
```

## Output

Exported files are saved to the `output/` directory with timestamped filenames.

For detailed documentation, see [CLAUDE.md](CLAUDE.md).
