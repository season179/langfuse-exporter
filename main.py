#!/usr/bin/env python3
"""
LangFuse Trace Export Script
Exports traces from LangFuse with environment and date range filtering.
"""

import os
import json
import time
from datetime import datetime
from pathlib import Path
from typing import Optional, List

import click
import pandas as pd
from dotenv import load_dotenv
from langfuse import get_client

# Load environment variables from .env file
load_dotenv()

# Output directory
OUTPUT_DIR = Path("output")
OUTPUT_DIR.mkdir(exist_ok=True)


def initialize_langfuse_client():
    """Initialize and return a LangFuse client with authentication."""
    # get_client() uses environment variables automatically
    # LANGFUSE_PUBLIC_KEY, LANGFUSE_SECRET_KEY, LANGFUSE_HOST
    public_key = os.getenv("LANGFUSE_PUBLIC_KEY")
    secret_key = os.getenv("LANGFUSE_SECRET_KEY")

    if not public_key or not secret_key:
        raise ValueError(
            "LangFuse credentials not found. Please set LANGFUSE_PUBLIC_KEY and "
            "LANGFUSE_SECRET_KEY in your .env file. See .env.example for reference."
        )

    # get_client() automatically uses environment variables
    client = get_client()

    # Verify authentication
    if not client.auth_check():
        raise ValueError("LangFuse authentication failed. Please check your credentials.")

    click.echo("✓ Connected to LangFuse successfully")
    return client


def fetch_traces_with_pagination(
    client,
    environment: str,
    from_date: datetime,
    to_date: datetime,
    limit: Optional[int] = None
) -> List[dict]:
    """
    Fetch traces from LangFuse with pagination.

    Args:
        client: LangFuse client instance
        environment: Environment filter (e.g., production, staging)
        from_date: Start date for filtering
        to_date: End date for filtering
        limit: Maximum number of traces to fetch (None for all)

    Returns:
        List of trace dictionaries
    """
    all_traces = []
    page = 1
    page_size = 50
    max_retries = 4

    click.echo(f"\nFetching traces from {environment} environment...")
    click.echo(f"Date range: {from_date.isoformat()} to {to_date.isoformat()}")

    while True:
        # Check if we've reached the limit
        if limit and len(all_traces) >= limit:
            click.echo(f"✓ Reached limit of {limit} traces")
            break

        # Retry logic for rate limiting
        for retry in range(max_retries):
            try:
                # Fetch traces using LangFuse SDK v3 API
                traces_response = client.api.trace.list(
                    from_timestamp=from_date,
                    to_timestamp=to_date,
                    environment=[environment] if environment else None,
                    limit=page_size,
                    page=page
                )
                break
            except Exception as e:
                if "429" in str(e) and retry < max_retries - 1:
                    sleep_time = 2 ** retry
                    click.echo(f"⚠ Rate limited. Retrying in {sleep_time}s...")
                    time.sleep(sleep_time)
                else:
                    raise

        # Extract traces from response
        if hasattr(traces_response, 'data'):
            page_traces = traces_response.data
        else:
            page_traces = traces_response

        if not page_traces:
            click.echo("✓ No more traces to fetch")
            break

        # Convert traces to dictionaries
        for trace in page_traces:
            if hasattr(trace, 'dict'):
                all_traces.append(trace.dict())
            elif hasattr(trace, '__dict__'):
                all_traces.append(trace.__dict__)
            else:
                all_traces.append(dict(trace))

        click.echo(f"  Fetched page {page}: {len(page_traces)} traces (total: {len(all_traces)})")

        # Check if we got fewer traces than page_size (last page)
        if len(page_traces) < page_size:
            click.echo("✓ Reached last page")
            break

        page += 1

    return all_traces


def export_to_json(traces: List[dict], filename: str) -> None:
    """Export traces to JSON file."""
    filepath = OUTPUT_DIR / filename
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(traces, f, indent=2, default=str)
    click.echo(f"✓ Exported to JSON: {filepath}")


def export_to_csv(traces: List[dict], filename: str) -> None:
    """Export traces to CSV file."""
    if not traces:
        click.echo("⚠ No traces to export to CSV")
        return

    # Convert to DataFrame and flatten nested fields
    df = pd.json_normalize(traces)

    filepath = OUTPUT_DIR / filename
    df.to_csv(filepath, index=False)
    click.echo(f"✓ Exported to CSV: {filepath}")


def generate_filename(environment: str, from_date: datetime, to_date: datetime, extension: str) -> str:
    """Generate a filename for the export."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    from_str = from_date.strftime("%Y-%m-%d")
    to_str = to_date.strftime("%Y-%m-%d")
    return f"traces_{environment}_{from_str}_to_{to_str}_{timestamp}.{extension}"


@click.command()
@click.option(
    '--env',
    '--environment',
    'environment',
    required=True,
    help='Environment to filter traces (e.g., production, staging, development)'
)
@click.option(
    '--from',
    'from_date',
    required=True,
    type=click.DateTime(formats=["%Y-%m-%d", "%Y-%m-%dT%H:%M:%S"]),
    help='Start date for filtering (format: YYYY-MM-DD or YYYY-MM-DDTHH:MM:SS)'
)
@click.option(
    '--to',
    'to_date',
    required=True,
    type=click.DateTime(formats=["%Y-%m-%d", "%Y-%m-%dT%H:%M:%S"]),
    help='End date for filtering (format: YYYY-MM-DD or YYYY-MM-DDTHH:MM:SS)'
)
@click.option(
    '--format',
    'output_format',
    type=click.Choice(['json', 'csv', 'both'], case_sensitive=False),
    default='json',
    help='Output format (json, csv, or both)'
)
@click.option(
    '--limit',
    type=int,
    default=None,
    help='Maximum number of traces to fetch (default: no limit)'
)
def main(environment: str, from_date: datetime, to_date: datetime, output_format: str, limit: Optional[int]):
    """
    Export traces from LangFuse with environment and date range filtering.

    Examples:

        # Export production traces for January 2025
        python main.py --env production --from 2025-01-01 --to 2025-01-31

        # Export to CSV with limit
        python main.py --env staging --from 2025-01-01 --to 2025-01-31 --format csv --limit 1000

        # Export to both formats
        python main.py --env production --from 2025-01-01 --to 2025-01-31 --format both
    """
    try:
        click.echo("=" * 60)
        click.echo("LangFuse Trace Export")
        click.echo("=" * 60)

        # Validate date range
        if from_date >= to_date:
            raise ValueError("Start date must be before end date")

        # Initialize LangFuse client
        client = initialize_langfuse_client()

        # Fetch traces
        traces = fetch_traces_with_pagination(
            client=client,
            environment=environment,
            from_date=from_date,
            to_date=to_date,
            limit=limit
        )

        if not traces:
            click.echo("\n⚠ No traces found matching the criteria")
            return

        click.echo(f"\n✓ Total traces fetched: {len(traces)}")

        # Export to requested format(s)
        click.echo("\nExporting traces...")

        if output_format in ['json', 'both']:
            json_filename = generate_filename(environment, from_date, to_date, 'json')
            export_to_json(traces, json_filename)

        if output_format in ['csv', 'both']:
            csv_filename = generate_filename(environment, from_date, to_date, 'csv')
            export_to_csv(traces, csv_filename)

        click.echo("\n" + "=" * 60)
        click.echo("✓ Export completed successfully!")
        click.echo("=" * 60)

    except ValueError as e:
        click.echo(f"\n✗ Error: {e}", err=True)
        raise click.Abort()
    except Exception as e:
        click.echo(f"\n✗ Unexpected error: {e}", err=True)
        raise


if __name__ == "__main__":
    main()
