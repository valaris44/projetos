from __future__ import annotations

import sqlite3
import urllib.request
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from contextlib import closing
from pathlib import Path


@dataclass(frozen=True)
class Opportunity:
    title: str
    url: str
    published: str = ""
    summary: str = ""


def parse_rss(xml_content: bytes) -> list[Opportunity]:
    root = ET.fromstring(xml_content)
    results = []
    for item in root.findall(".//item"):
        title = (item.findtext("title") or "").strip()
        url = (item.findtext("link") or "").strip()
        if title and url:
            results.append(Opportunity(title, url, (item.findtext("pubDate") or "").strip(), (item.findtext("description") or "").strip()))
    return results


def fetch_rss(url: str, timeout: int = 15) -> list[Opportunity]:
    request = urllib.request.Request(url, headers={"User-Agent": "OpportunityRadar/0.1"})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        if response.status != 200:
            raise RuntimeError(f"Feed returned HTTP {response.status}")
        return parse_rss(response.read())


def initialize_database(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(path)) as connection, connection:
        connection.execute("""CREATE TABLE IF NOT EXISTS opportunities (
            url TEXT PRIMARY KEY, title TEXT NOT NULL, published TEXT NOT NULL,
            summary TEXT NOT NULL, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )""")


def save_opportunities(path: Path, opportunities: list[Opportunity]) -> int:
    initialize_database(path)
    with closing(sqlite3.connect(path)) as connection, connection:
        before = connection.total_changes
        connection.executemany(
            "INSERT OR IGNORE INTO opportunities(url, title, published, summary) VALUES (?, ?, ?, ?)",
            [(item.url, item.title, item.published, item.summary) for item in opportunities],
        )
        return connection.total_changes - before


def list_opportunities(path: Path, keyword: str = "") -> list[dict[str, str]]:
    initialize_database(path)
    with closing(sqlite3.connect(path)) as connection, connection:
        connection.row_factory = sqlite3.Row
        rows = connection.execute("SELECT title, url, published, summary FROM opportunities ORDER BY created_at DESC").fetchall()
    terms = keyword.casefold().split()
    return [dict(row) for row in rows if all(term in f"{row['title']} {row['summary']}".casefold() for term in terms)]


def send_webhook(url: str, opportunity: Opportunity, timeout: int = 10) -> None:
    import json

    payload = json.dumps({"title": opportunity.title, "url": opportunity.url, "published": opportunity.published}).encode()
    request = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(request, timeout=timeout) as response:
        if not 200 <= response.status < 300:
            raise RuntimeError(f"Webhook returned HTTP {response.status}")
