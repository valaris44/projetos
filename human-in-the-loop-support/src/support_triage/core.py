from __future__ import annotations

import sqlite3
from contextlib import closing
from pathlib import Path
from uuid import uuid4


CATEGORIES = {
    "billing": ("cobrança", "fatura", "pagamento", "invoice", "payment"),
    "access": ("login", "senha", "acesso", "password", "account"),
    "technical": ("erro", "falha", "bug", "error", "crash"),
}
URGENT_TERMS = ("urgente", "parado", "indisponível", "urgent", "outage", "blocked")


def classify(message: str) -> dict[str, str | float]:
    normalized = message.casefold()
    category = "other"
    confidence = 0.4
    for candidate, terms in CATEGORIES.items():
        if any(term in normalized for term in terms):
            category, confidence = candidate, 0.8
            break
    priority = "high" if any(term in normalized for term in URGENT_TERMS) else "normal"
    return {"category": category, "priority": priority, "confidence": confidence}


def initialize_database(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(path)) as connection, connection:
        connection.execute("""CREATE TABLE IF NOT EXISTS tickets (
            id TEXT PRIMARY KEY, message TEXT NOT NULL, category TEXT NOT NULL,
            priority TEXT NOT NULL, confidence REAL NOT NULL, status TEXT NOT NULL DEFAULT 'pending_review',
            reviewer_category TEXT, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )""")


def submit_ticket(path: Path, message: str, ticket_id: str | None = None) -> dict[str, str | float]:
    clean_message = message.strip()
    if not 10 <= len(clean_message) <= 4000:
        raise ValueError("message must contain between 10 and 4000 characters")
    identifier = ticket_id or str(uuid4())
    prediction = classify(clean_message)
    initialize_database(path)
    with closing(sqlite3.connect(path)) as connection, connection:
        connection.execute("""INSERT OR IGNORE INTO tickets(id, message, category, priority, confidence)
            VALUES (?, ?, ?, ?, ?)""", (identifier, clean_message, prediction["category"], prediction["priority"], prediction["confidence"]))
        row = connection.execute("SELECT id, message, category, priority, confidence, status, reviewer_category FROM tickets WHERE id=?", (identifier,)).fetchone()
    if row is None:
        raise RuntimeError("Ticket could not be stored")
    return dict(zip(("id", "message", "category", "priority", "confidence", "status", "reviewer_category"), row))


def review_ticket(path: Path, ticket_id: str, category: str, status: str = "reviewed") -> bool:
    allowed_categories = set(CATEGORIES) | {"other"}
    if category not in allowed_categories or status not in {"reviewed", "needs_followup"}:
        raise ValueError("invalid review category or status")
    initialize_database(path)
    with closing(sqlite3.connect(path)) as connection, connection:
        cursor = connection.execute("UPDATE tickets SET reviewer_category=?, status=? WHERE id=?", (category, status, ticket_id))
        return cursor.rowcount == 1
