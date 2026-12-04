from __future__ import annotations

import argparse
import os
from pathlib import Path

from grounded_assistant.core import answer_question, ingest_directory


def main() -> None:
    parser = argparse.ArgumentParser(description="Index local Markdown/text documents and ask grounded questions.")
    commands = parser.add_subparsers(dest="command", required=True)
    ingest = commands.add_parser("ingest")
    ingest.add_argument("--documents", type=Path, default=Path("documents"))
    ingest.add_argument("--database", type=Path, default=Path("data/knowledge.sqlite3"))
    ask = commands.add_parser("ask")
    ask.add_argument("question")
    ask.add_argument("--database", type=Path, default=Path("data/knowledge.sqlite3"))
    args = parser.parse_args()
    if args.command == "ingest":
        print(f"Indexed {ingest_directory(args.documents, args.database)} new text chunks.")
    else:
        result = answer_question(args.question, args.database, os.getenv("OPENAI_API_KEY"), os.getenv("OPENAI_MODEL", "gpt-4o-mini"))
        print(result["answer"])
        for source in result["sources"]:
            print(f"Source: {source['source']}#{source['chunk']}")


if __name__ == "__main__":
    main()
