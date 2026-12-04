from __future__ import annotations

import argparse
import os
from pathlib import Path

from radar.core import fetch_rss, list_opportunities, save_opportunities, send_webhook


def main() -> None:
    parser = argparse.ArgumentParser(description="Collect and filter opportunities from an RSS feed.")
    parser.add_argument("--database", type=Path, default=Path("data/opportunities.sqlite3"))
    commands = parser.add_subparsers(dest="command", required=True)
    sync = commands.add_parser("sync")
    sync.add_argument("--feed", required=True)
    commands.add_parser("list").add_argument("--keyword", default="")
    args = parser.parse_args()

    if args.command == "sync":
        opportunities = fetch_rss(args.feed)
        inserted = save_opportunities(args.database, opportunities)
        webhook = os.getenv("RADAR_WEBHOOK_URL")
        if webhook:
            for item in opportunities:
                try:
                    send_webhook(webhook, item)
                except OSError as error:
                    print(f"WARN: webhook failed for {item.url}: {error}")
        print(f"Fetched {len(opportunities)} items; inserted {inserted} new opportunities.")
    else:
        for item in list_opportunities(args.database, args.keyword):
            print(f"{item['published']} | {item['title']} | {item['url']}")


if __name__ == "__main__":
    main()
