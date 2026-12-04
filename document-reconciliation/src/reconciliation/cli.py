from __future__ import annotations

import argparse
from pathlib import Path

from reconciliation.core import run_reconciliation


def main() -> None:
    parser = argparse.ArgumentParser(description="Reconcile a transaction CSV against text or PDF documents.")
    parser.add_argument("--transactions", type=Path, required=True)
    parser.add_argument("--documents", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    report = run_reconciliation(args.transactions, args.documents, args.output)
    counts = {}
    for row in report:
        counts[row["status"]] = counts.get(row["status"], 0) + 1
    print(f"Processed {len(report)} transactions: {counts}")
    print(f"Report written to {args.output}")


if __name__ == "__main__":
    main()
