# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a Python project that exports traces from LangFuse with environment and date range filtering. The project uses Python 3.12 and is managed with `uv` for package management.

## Setup

### 1. Install Dependencies
```bash
uv sync              # Install all dependencies from pyproject.toml
```

### 2. Configure LangFuse Credentials
Copy the example environment file and add your credentials:
```bash
cp .env.example .env
```

Edit `.env` and add your LangFuse credentials:
- `LANGFUSE_PUBLIC_KEY` - Your LangFuse public key (starts with pk-lf-)
- `LANGFUSE_SECRET_KEY` - Your LangFuse secret key (starts with sk-lf-)
- `LANGFUSE_HOST` - Your LangFuse instance URL (default: https://cloud.langfuse.com)

## Usage

### Basic Usage
Export traces with environment and date range filtering:

```bash
# Export production traces for January 2025
python main.py --env production --from 2025-01-01 --to 2025-01-31

# Export staging traces to CSV
python main.py --env staging --from 2025-01-01 --to 2025-01-14 --format csv

# Export to both JSON and CSV formats
python main.py --env production --from 2025-01-01 --to 2025-01-31 --format both

# Limit the number of traces
python main.py --env production --from 2025-01-01 --to 2025-01-31 --limit 1000
```

### CLI Parameters

- `--env` / `--environment` (required): Environment to filter traces (e.g., production, staging, development)
- `--from` (required): Start date for filtering (format: YYYY-MM-DD or YYYY-MM-DDTHH:MM:SS)
- `--to` (required): End date for filtering (format: YYYY-MM-DD or YYYY-MM-DDTHH:MM:SS)
- `--format` (optional): Output format - json, csv, or both (default: json)
- `--limit` (optional): Maximum number of traces to fetch (default: no limit)

### Get Help
```bash
python main.py --help
```

## Output

Exported traces are saved in the `output/` directory with timestamped filenames:
```
output/
├── traces_production_2025-01-01_to_2025-01-31_20250114_143022.json
└── traces_production_2025-01-01_to_2025-01-31_20250114_143022.csv
```

## Project Structure

- `main.py` - Main CLI script for exporting traces
- `pyproject.toml` - Project configuration and dependencies
- `.python-version` - Specifies Python 3.12
- `.env.example` - Template for environment variables
- `output/` - Directory where exported traces are saved

## Package Management

This project uses `uv` for dependency management:
```bash
uv sync              # Sync dependencies from pyproject.toml
uv add <package>     # Add a new dependency
uv remove <package>  # Remove a dependency
```

## Features

- **Environment Filtering**: Filter traces by environment (production, staging, etc.)
- **Date Range Filtering**: Export traces within specific date ranges
- **Multiple Export Formats**: Export to JSON, CSV, or both
- **Automatic Pagination**: Handles large datasets with automatic pagination
- **Rate Limiting**: Includes retry logic for API rate limits
- **Progress Indicators**: Shows progress during trace fetching
