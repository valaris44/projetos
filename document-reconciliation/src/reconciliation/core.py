from __future__ import annotations

import csv
import re
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from pathlib import Path


@dataclass(frozen=True)
class Transaction:
    reference: str
    date: str
    amount: Decimal


def load_transactions(path: Path) -> list[Transaction]:
    with path.open(newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)
        required = {"reference", "date", "amount"}
        if not required.issubset(reader.fieldnames or []):
            raise ValueError("CSV must include reference, date, and amount columns")
        rows = []
        for line, row in enumerate(reader, start=2):
            try:
                rows.append(Transaction(row["reference"].strip(), row["date"].strip(), _amount(row["amount"])))
            except (AttributeError, InvalidOperation, ValueError) as error:
                raise ValueError(f"Invalid transaction at CSV line {line}: {error}") from error
        return rows


def read_document(path: Path) -> str:
    if path.suffix.lower() == ".txt":
        return path.read_text(encoding="utf-8")
    if path.suffix.lower() == ".pdf":
        try:
            import pdfplumber
        except ImportError as error:
            raise RuntimeError("PDF support requires pdfplumber; install project dependencies") from error
        with pdfplumber.open(path) as pdf:
            return "\n".join(page.extract_text() or "" for page in pdf.pages)
    raise ValueError(f"Unsupported document type: {path.suffix}")


def parse_document(text: str) -> Transaction:
    fields = {}
    for line in text.splitlines():
        match = re.match(r"\s*(reference|date|amount)\s*:\s*(.*?)\s*$", line, re.IGNORECASE)
        if match:
            fields[match.group(1).lower()] = match.group(2)
    missing = {"reference", "date", "amount"} - fields.keys()
    if missing:
        raise ValueError(f"Document is missing fields: {', '.join(sorted(missing))}")
    return Transaction(fields["reference"].strip(), fields["date"].strip(), _amount(fields["amount"]))


def reconcile(transactions: list[Transaction], documents: list[tuple[str, Transaction]]) -> list[dict[str, str]]:
    by_reference: dict[str, list[Transaction]] = {}
    for document_name, document in documents:
        by_reference.setdefault(document.reference, []).append(document)

    report = []
    for transaction in transactions:
        matches = by_reference.get(transaction.reference, [])
        if not matches:
            status = "missing_document"
        elif len(matches) > 1:
            status = "duplicate_documents"
        elif matches[0].date != transaction.date or matches[0].amount != transaction.amount:
            status = "mismatch"
        else:
            status = "matched"
        report.append({
            "reference": transaction.reference,
            "date": transaction.date,
            "amount": str(transaction.amount),
            "status": status,
            "document_count": str(len(matches)),
        })
    return report


def _amount(value: str) -> Decimal:
    normalized = value.strip().replace("R$", "").replace(" ", "")
    if "," in normalized:
        normalized = normalized.replace(".", "").replace(",", ".")
    amount = Decimal(normalized)
    if not amount.is_finite():
        raise ValueError("amount must be finite")
    return amount.quantize(Decimal("0.01"))


def run_reconciliation(transaction_file: Path, document_dir: Path, output_file: Path) -> list[dict[str, str]]:
    transactions = load_transactions(transaction_file)
    documents = []
    errors = []
    for path in sorted(document_dir.iterdir()):
        if path.suffix.lower() not in {".txt", ".pdf"}:
            continue
        try:
            documents.append((path.name, parse_document(read_document(path))))
        except (OSError, ValueError, RuntimeError) as error:
            errors.append(f"{path.name}: {error}")

    report = reconcile(transactions, documents)
    output_file.parent.mkdir(parents=True, exist_ok=True)
    with output_file.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(report[0]) if report else ["reference", "date", "amount", "status", "document_count"])
        writer.writeheader()
        writer.writerows(report)
    if errors:
        for error in errors:
            print(f"WARN: {error}")
    return report
