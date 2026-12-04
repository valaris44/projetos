from __future__ import annotations

import hashlib
import math
import re
import sqlite3
from collections import Counter
from contextlib import closing
from pathlib import Path


TOKEN_PATTERN = re.compile(r"[\wÀ-ÿ]{2,}", re.UNICODE)


def tokenize(text: str) -> list[str]:
    return [token.casefold() for token in TOKEN_PATTERN.findall(text)]


def split_into_chunks(text: str, max_chars: int = 900) -> list[str]:
    chunks = []
    current = ""
    for paragraph in re.split(r"\n\s*\n", text):
        paragraph = " ".join(paragraph.split())
        if not paragraph:
            continue
        while len(paragraph) > max_chars:
            if current:
                chunks.append(current)
                current = ""
            boundary = paragraph.rfind(" ", 0, max_chars)
            boundary = boundary if boundary > 0 else max_chars
            chunks.append(paragraph[:boundary].strip())
            paragraph = paragraph[boundary:].strip()
        if current and len(current) + len(paragraph) + 1 > max_chars:
            chunks.append(current)
            current = paragraph
        else:
            current = f"{current} {paragraph}".strip()
    if current:
        chunks.append(current)
    return chunks


def initialize_database(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(path)) as connection, connection:
        connection.execute("""CREATE TABLE IF NOT EXISTS chunks (
            id TEXT PRIMARY KEY, source TEXT NOT NULL, chunk_index INTEGER NOT NULL,
            content TEXT NOT NULL, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )""")


def ingest_directory(source_dir: Path, database: Path) -> int:
    initialize_database(database)
    inserted = 0
    with closing(sqlite3.connect(database)) as connection, connection:
        for path in sorted(source_dir.rglob("*")):
            if not path.is_file() or path.suffix.lower() not in {".md", ".txt"}:
                continue
            text = path.read_text(encoding="utf-8")
            source = path.relative_to(source_dir).as_posix()
            for index, content in enumerate(split_into_chunks(text)):
                identifier = hashlib.sha256(f"{source}:{index}:{content}".encode()).hexdigest()
                cursor = connection.execute("INSERT OR IGNORE INTO chunks(id, source, chunk_index, content) VALUES (?, ?, ?, ?)", (identifier, source, index, content))
                inserted += cursor.rowcount
    return inserted


def retrieve(question: str, database: Path, limit: int = 3) -> list[dict[str, str | float]]:
    initialize_database(database)
    terms = tokenize(question)
    if not terms:
        return []
    with closing(sqlite3.connect(database)) as connection:
        rows = connection.execute("SELECT source, chunk_index, content FROM chunks").fetchall()
    if not rows:
        return []
    tokenized = [tokenize(row[2]) for row in rows]
    doc_frequency = Counter(term for term in set(terms) for document in tokenized if term in document)
    average_length = sum(map(len, tokenized)) / len(tokenized) or 1
    scored = []
    for row, tokens in zip(rows, tokenized):
        frequencies = Counter(tokens)
        score = 0.0
        for term in terms:
            frequency = frequencies[term]
            if not frequency:
                continue
            inverse_frequency = math.log(1 + (len(rows) - doc_frequency[term] + 0.5) / (doc_frequency[term] + 0.5))
            score += inverse_frequency * frequency * 2.2 / (frequency + 1.2 * (0.25 + 0.75 * len(tokens) / average_length))
        if score > 0:
            scored.append({"source": row[0], "chunk": row[1], "content": row[2], "score": score})
    return sorted(scored, key=lambda item: float(item["score"]), reverse=True)[:limit]


def answer_question(question: str, database: Path, api_key: str | None = None, model: str = "gpt-4o-mini") -> dict[str, object]:
    passages = retrieve(question, database)
    if not passages:
        return {"answer": "Não encontrei evidências nos documentos indexados.", "sources": []}
    sources = [{"source": item["source"], "chunk": item["chunk"]} for item in passages]
    context = "\n\n".join(f"[{item['source']}#{item['chunk']}] {item['content']}" for item in passages)
    if not api_key:
        return {"answer": str(passages[0]["content"]), "sources": sources, "mode": "extractive"}

    import json
    import urllib.request

    payload = json.dumps({"model": model, "messages": [
        {"role": "system", "content": "Responda somente com base no contexto. Se faltar evidência, diga isso. Cite as fontes usando [arquivo#trecho]."},
        {"role": "user", "content": f"Pergunta: {question}\n\nContexto:\n{context}"},
    ]}).encode()
    request = urllib.request.Request("https://api.openai.com/v1/chat/completions", data=payload, headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(request, timeout=30) as response:
        result = json.loads(response.read().decode("utf-8"))
    return {"answer": result["choices"][0]["message"]["content"], "sources": sources, "mode": "llm"}
