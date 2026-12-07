"""SQLite persistence for processed documents and their review state.

Statuses: auto_approved (no flags), needs_review, approved (a human checked it),
failed (extraction error; also lands in the review list).
"""
from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from .normalize import norm_code, norm_text
from .schema import ExtractionRun, Invoice

SCHEMA = """
CREATE TABLE IF NOT EXISTS documents (
    id INTEGER PRIMARY KEY,
    sha256 TEXT UNIQUE NOT NULL,
    file_path TEXT NOT NULL,
    original_name TEXT NOT NULL,
    source TEXT NOT NULL,
    status TEXT NOT NULL,
    dedupe_key TEXT,
    invoice_json TEXT,
    run_json TEXT NOT NULL,
    created_at TEXT NOT NULL,
    reviewed_at TEXT
);
CREATE INDEX IF NOT EXISTS ix_documents_dedupe ON documents(dedupe_key);
CREATE INDEX IF NOT EXISTS ix_documents_status ON documents(status);
"""


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def dedupe_key(inv: Invoice) -> str | None:
    """Same seller + same invoice number = same invoice, however it arrived."""
    seller, number = norm_text(inv.seller.value), norm_code(inv.invoice_no.value)
    if not seller or not number:
        return None
    return f"{seller[:40]}|{number}"


class Store:
    def __init__(self, path: Path):
        path.parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(path, check_same_thread=False)
        self.db.row_factory = sqlite3.Row
        self.db.executescript(SCHEMA)

    def has_file(self, sha256: str) -> bool:
        return self.db.execute("SELECT 1 FROM documents WHERE sha256=?", (sha256,)).fetchone() is not None

    def find_duplicate(self, key: str | None) -> int | None:
        if not key:
            return None
        row = self.db.execute("SELECT id FROM documents WHERE dedupe_key=? ORDER BY id LIMIT 1", (key,)).fetchone()
        return row["id"] if row else None

    def add(self, sha256: str, file_path: Path, original_name: str, source: str, run: ExtractionRun) -> int:
        inv = run.invoice
        key = dedupe_key(inv) if inv else None
        if inv:
            dup = self.find_duplicate(key)
            if dup is not None:
                inv.doc_flags.append(f"possible duplicate of document #{dup} (same seller and invoice number)")
        if inv is None:
            status = "failed"
        else:
            status = "needs_review" if inv.needs_review else "auto_approved"
        cur = self.db.execute(
            "INSERT INTO documents (sha256, file_path, original_name, source, status, dedupe_key,"
            " invoice_json, run_json, created_at) VALUES (?,?,?,?,?,?,?,?,?)",
            (sha256, str(file_path), original_name, source, status, key,
             inv.model_dump_json() if inv else None, run.model_dump_json(exclude={"invoice"}), _now()),
        )
        self.db.commit()
        return cur.lastrowid

    def get(self, doc_id: int) -> sqlite3.Row | None:
        return self.db.execute("SELECT * FROM documents WHERE id=?", (doc_id,)).fetchone()

    def invoice(self, row: sqlite3.Row) -> Invoice | None:
        return Invoice.model_validate_json(row["invoice_json"]) if row["invoice_json"] else None

    def list(self, status: str | None = None) -> list[sqlite3.Row]:
        if status:
            return self.db.execute("SELECT * FROM documents WHERE status=? ORDER BY id", (status,)).fetchall()
        return self.db.execute("SELECT * FROM documents ORDER BY id").fetchall()

    def approve(self, doc_id: int, inv: Invoice) -> None:
        self.db.execute(
            "UPDATE documents SET invoice_json=?, status='approved', reviewed_at=?, dedupe_key=? WHERE id=?",
            (inv.model_dump_json(), _now(), dedupe_key(inv), doc_id),
        )
        self.db.commit()

    def counts(self) -> dict[str, int]:
        rows = self.db.execute("SELECT status, COUNT(*) n FROM documents GROUP BY status").fetchall()
        return {r["status"]: r["n"] for r in rows}

    @staticmethod
    def run_info(row: sqlite3.Row) -> dict:
        return json.loads(row["run_json"])
