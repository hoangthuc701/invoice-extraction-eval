"""Bring documents in: loose files, folders, and .eml emails with attachments.

Each file is stored once by content hash (re-sending the same PDF is a no-op),
extracted, validated, checked for duplicates and saved with a review status.
"""
from __future__ import annotations

import email
import hashlib
import os
from email import policy
from pathlib import Path
from typing import Iterator

from .documents import SUPPORTED_SUFFIXES
from .extract import extract
from .providers import Settings
from .store import Store
from .validate import deployment_country, validate

VAR = Path(os.getenv("APP_DATA_DIR", Path(__file__).resolve().parents[1] / "var"))


def attachments(eml_path: Path) -> Iterator[tuple[str, bytes]]:
    """(filename, bytes) for every supported attachment in an email."""
    msg = email.message_from_bytes(eml_path.read_bytes(), policy=policy.default)
    for part in msg.iter_attachments():
        name = part.get_filename() or ""
        if Path(name).suffix.lower() in SUPPORTED_SUFFIXES:
            yield name, part.get_content()


def iter_inputs(path: Path) -> Iterator[tuple[str, str, bytes]]:
    """(source, original name, bytes) for a file, an .eml, or everything in a folder."""
    files = sorted(p for p in path.rglob("*") if p.is_file()) if path.is_dir() else [path]
    for f in files:
        suffix = f.suffix.lower()
        if suffix == ".eml":
            for name, data in attachments(f):
                yield f"email:{f.name}", name, data
        elif suffix in SUPPORTED_SUFFIXES:
            yield f"file:{f.name}", f.name, f.read_bytes()


def ingest_bytes(store: Store, settings: Settings, source: str, name: str, data: bytes) -> tuple[int | None, str]:
    """Process one document. Returns (row id or None if already seen, status text)."""
    sha = hashlib.sha256(data).hexdigest()
    if store.has_file(sha):
        return None, "already processed (same file)"
    files = VAR / "files"
    files.mkdir(parents=True, exist_ok=True)
    stored = files / f"{sha[:16]}{Path(name).suffix.lower()}"
    stored.write_bytes(data)
    run = extract(stored, settings, doc_id=Path(name).stem)
    if run.invoice:
        validate(run.invoice, country=deployment_country())
    row_id = store.add(sha, stored, name, source, run)
    return row_id, store.get(row_id)["status"]


def ingest_path(store: Store, settings: Settings, path: Path) -> list[tuple[str, int | None, str]]:
    results = []
    for source, name, data in iter_inputs(path):
        row_id, status = ingest_bytes(store, settings, source, name, data)
        print(f"{source} / {name}: {status}", flush=True)
        results.append((name, row_id, status))
    return results
