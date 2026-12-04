from __future__ import annotations

import json
import sqlite3
import urllib.request
from contextlib import closing
from pathlib import Path
from typing import Any


REQUIRED_FIELDS = {"municipality_id", "municipality", "indicator", "period", "value"}


def normalize_records(payload: Any) -> list[tuple[str, str, str, str, float]]:
    if not isinstance(payload, list):
        raise ValueError("API response must be a JSON array")
    records = []
    for index, row in enumerate(payload):
        if not isinstance(row, dict) or not REQUIRED_FIELDS.issubset(row):
            raise ValueError(f"Record {index} is missing required fields")
        try:
            value = float(row["value"])
        except (TypeError, ValueError) as error:
            raise ValueError(f"Record {index} has a non-numeric value") from error
        if not row["municipality_id"] or not row["indicator"] or not row["period"]:
            raise ValueError(f"Record {index} has an empty identifier")
        records.append((str(row["municipality_id"]), str(row["municipality"]), str(row["indicator"]), str(row["period"]), value))
    return records


def fetch_records(url: str, timeout: int = 20) -> list[tuple[str, str, str, str, float]]:
    request = urllib.request.Request(url, headers={"Accept": "application/json", "User-Agent": "MunicipalIndicatorsETL/0.1"})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        if response.status != 200:
            raise RuntimeError(f"Source returned HTTP {response.status}")
        return normalize_records(json.loads(response.read().decode("utf-8")))


def initialize_database(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(path)) as connection, connection:
        connection.execute("""CREATE TABLE IF NOT EXISTS indicators (
            municipality_id TEXT NOT NULL, municipality TEXT NOT NULL, indicator TEXT NOT NULL,
            period TEXT NOT NULL, value REAL NOT NULL, updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            PRIMARY KEY (municipality_id, indicator, period)
        )""")


def upsert_records(path: Path, records: list[tuple[str, str, str, str, float]]) -> int:
    initialize_database(path)
    with closing(sqlite3.connect(path)) as connection, connection:
        before = connection.total_changes
        connection.executemany("""INSERT INTO indicators(municipality_id, municipality, indicator, period, value)
            VALUES (?, ?, ?, ?, ?) ON CONFLICT(municipality_id, indicator, period) DO UPDATE SET
            municipality=excluded.municipality, value=excluded.value, updated_at=CURRENT_TIMESTAMP""", records)
        return connection.total_changes - before


def query_records(path: Path, municipality_id: str | None = None) -> list[dict[str, str | float]]:
    initialize_database(path)
    with closing(sqlite3.connect(path)) as connection, connection:
        connection.row_factory = sqlite3.Row
        if municipality_id:
            rows = connection.execute("SELECT * FROM indicators WHERE municipality_id=? ORDER BY indicator, period", (municipality_id,)).fetchall()
        else:
            rows = connection.execute("SELECT * FROM indicators ORDER BY municipality_id, indicator, period").fetchall()
    return [{key: row[key] for key in ("municipality_id", "municipality", "indicator", "period", "value", "updated_at")} for row in rows]
