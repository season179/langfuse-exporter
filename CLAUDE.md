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
# Export production traces for November 2025
uv run python main.py --env production --from 2025-11-14 --to 2025-11-15

# Export staging traces to CSV
uv run python main.py --env staging --from 2025-11-14 --to 2025-11-15 --format csv

# Export to both JSON and CSV formats
uv run python main.py --env production --from 2025-11-14 --to 2025-11-15 --format both

# Limit the number of traces
uv run python main.py --env production --from 2025-11-14 --to 2025-11-15 --limit 1000
```

### CLI Parameters

- `--env` / `--environment` (required): Environment to filter traces (e.g., production, staging, development)
- `--from` (required): Start date for filtering (format: YYYY-MM-DD or YYYY-MM-DDTHH:MM:SS)
- `--to` (required): End date for filtering (format: YYYY-MM-DD or YYYY-MM-DDTHH:MM:SS)
- `--format` (optional): Output format - json, csv, or both (default: json)
- `--limit` (optional): Maximum number of traces to fetch (default: no limit)

### Get Help
```bash
uv run python main.py --help
```

## Output

Exported traces are saved in the `output/` directory with timestamped filenames:
```
output/
├── traces_production_2025-11-14_to_2025-11-15_20251114_143022.json
└── traces_production_2025-11-14_to_2025-11-15_20251114_143022.csv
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

- **Complete Trace Export**: Exports full trace data including ALL nested observations (generations, spans, events, tool calls, etc.)
- **Environment Filtering**: Filter traces by environment in metadata (production, staging, etc.)
- **Date Range Filtering**: Export traces within specific date ranges
- **Multiple Export Formats**: Export to JSON, CSV, or both
- **Comprehensive Data**: Includes LLM calls, model usage, costs, tokens, prompts, completions, and tool calls
- **Multi-turn Conversations**: Preserves conversation hierarchy via parent-child observation relationships
- **Automatic Pagination**: Handles large datasets with automatic pagination
- **Rate Limiting**: Includes retry logic for API rate limits
- **Progress Indicators**: Shows progress during trace fetching
- **Summary Statistics**: Calculates and displays total costs, tokens, observation types, and model usage

## What Gets Exported

### Trace Data Structure
Each export includes:

1. **Export Metadata**:
   - Export timestamp
   - Environment filter
   - Date range
   - Summary statistics (total traces, observations, costs, tokens)

2. **Complete Traces** with:
   - Trace metadata (ID, name, user_id, session_id, tags, version, etc.)
   - Full input/output
   - All nested **observations** including:

### Observation Types Captured

- **Generations**: LLM calls with:
  - Model name and parameters (temperature, max_tokens, etc.)
  - Complete prompts and completions
  - Token usage (input, output, total)
  - Costs in USD
  - Streaming response times
  - Function/tool call details

- **Spans**: Generic work units with:
  - Duration tracking (start/end times)
  - Input/output data
  - Metadata and status
  - Parent-child relationships

- **Events**: Discrete actions with timestamps

- **Tools**: Function/tool calls with arguments and results

- **Chains**: Application step sequences

- **Retrievers**: Data retrieval operations (RAG, vector search)

- **Agents**: Flow decision points

- **Embeddings**: Embedding generation calls

- **Guardrails**: Safety check results

### Hierarchy & Relationships
- All observations include `parentObservationId` to preserve nesting
- Multi-turn conversations linked via `session_id`
- Complete conversation flows are maintained

### Example JSON Export Structure
```json
{
  "export_metadata": {
    "export_date": "2025-11-14T14:30:22.123456",
    "environment": "production",
    "date_range": {
      "from": "2025-11-14T00:00:00",
      "to": "2025-11-15T23:59:59"
    },
    "statistics": {
      "total_traces": 150,
      "total_observations": 1250,
      "observation_types": {
        "GENERATION": 450,
        "SPAN": 600,
        "EVENT": 200
      },
      "total_cost_usd": 12.4567,
      "total_tokens": {
        "input": 125000,
        "output": 45000,
        "total": 170000
      },
      "model_usage": {
        "gpt-4o": {"count": 300, "total_cost": 8.5},
        "gpt-4o-mini": {"count": 150, "total_cost": 3.95}
      }
    }
  },
  "traces": [
    {
      "id": "trace_abc123",
      "name": "chat_completion",
      "userId": "user_456",
      "sessionId": "session_789",
      "input": {"message": "..."},
      "output": {"response": "..."},
      "metadata": {"environment": "production"},
      "observations": [
        {
          "id": "obs_xyz",
          "type": "GENERATION",
          "model": "gpt-4o",
          "usage": {"input": 100, "output": 50, "total": 150},
          "calculatedTotalCost": 0.0023,
          "input": {"messages": [...]},
          "output": {"choices": [...]},
          "parentObservationId": null
        }
      ]
    }
  ]
}
```
