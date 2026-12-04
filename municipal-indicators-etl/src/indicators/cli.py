from __future__ import annotations

import argparse
from pathlib import Path

from indicators.core import fetch_records, upsert_records


def main() -> None:
    parser = argparse.ArgumentParser(description="Ingest normalized municipal indicators from a JSON API.")
    parser.add_argument("--database", type=Path, default=Path("data/indicators.sqlite3"))
    parser.add_argument("--source-url", required=True, help="Endpoint returning the documented JSON array format")
    args = parser.parse_args()
    records = fetch_records(args.source_url)
    changed = upsert_records(args.database, records)
    print(f"Fetched {len(records)} records; inserted or updated {changed} rows.")


if __name__ == "__main__":
    main()
