"""Local persistence: SQLite metadata index + JSON files on disk.

Layout (all under config.DATA_DIR):
  thatcontract.db                 — metadata index (contracts table)
  contracts/<id>.json             — raw extracted text + meta
  analysis/<id>.json              — the full ContractReport
  ocr/<id>.json                   — OCR notes (if any)
  reports/<id>.<fmt>              — rendered reports (cached on demand)
  comparisons/<hash>.json         — comparison reports
  chat/<id>.jsonl                 — chat history per contract

Everything is local; nothing leaves the machine.
"""
from __future__ import annotations

import json
import sqlite3
import threading
from pathlib import Path
from typing import Any, Optional

from . import config

_lock = threading.Lock()


_SCHEMA = """
    CREATE TABLE IF NOT EXISTS contracts (
        id TEXT PRIMARY KEY,
        fileName TEXT NOT NULL,
        contractType TEXT NOT NULL,
        health TEXT NOT NULL,
        createdAt TEXT NOT NULL,
        model TEXT
    )
"""


def _connect() -> sqlite3.Connection:
    config.ensure_dirs()
    conn = sqlite3.connect(config.DB_PATH)
    conn.row_factory = sqlite3.Row
    # Ensure the schema exists for every connection. CREATE TABLE IF NOT EXISTS
    # is cheap and makes the store robust even if startup init was skipped
    # (e.g. under TestClient without the lifespan context, or after a wipe).
    conn.execute(_SCHEMA)
    return conn


def init_db() -> None:
    config.ensure_dirs()
    with _lock, _connect() as conn:
        conn.commit()


# --------------------------------------------------------------------------
# JSON file helpers
# --------------------------------------------------------------------------
def _path(sub: str, name: str) -> Path:
    return config.DATA_DIR / sub / name


def write_json(sub: str, name: str, data: Any) -> None:
    config.ensure_dirs()
    p = _path(sub, name)
    p.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def read_json(sub: str, name: str) -> Optional[Any]:
    p = _path(sub, name)
    if not p.exists():
        return None
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        return None


# --------------------------------------------------------------------------
# Contract CRUD
# --------------------------------------------------------------------------
def save_contract(report: dict, raw_text: str, ocr_notes: list[str] | None = None) -> None:
    """Persist a full ContractReport + its source text + index row."""
    cid = report["id"]
    write_json("analysis", f"{cid}.json", report)
    write_json(
        "contracts",
        f"{cid}.json",
        {"id": cid, "fileName": report["fileName"], "text": raw_text},
    )
    if ocr_notes:
        write_json("ocr", f"{cid}.json", {"id": cid, "notes": ocr_notes})

    with _lock, _connect() as conn:
        conn.execute(
            """
            INSERT INTO contracts (id, fileName, contractType, health, createdAt, model)
            VALUES (?, ?, ?, ?, ?, ?)
            ON CONFLICT(id) DO UPDATE SET
                fileName=excluded.fileName,
                contractType=excluded.contractType,
                health=excluded.health,
                createdAt=excluded.createdAt,
                model=excluded.model
            """,
            (
                cid,
                report["fileName"],
                report["contractType"],
                report["health"],
                report["createdAt"],
                report.get("model", ""),
            ),
        )
        conn.commit()


def list_contracts() -> list[dict]:
    with _lock, _connect() as conn:
        rows = conn.execute(
            "SELECT id, fileName, contractType, health, createdAt FROM contracts "
            "ORDER BY createdAt DESC"
        ).fetchall()
    return [dict(r) for r in rows]


def get_report(cid: str) -> Optional[dict]:
    return read_json("analysis", f"{cid}.json")


def get_contract_text(cid: str) -> Optional[str]:
    data = read_json("contracts", f"{cid}.json")
    if data:
        return data.get("text", "")
    return None


def delete_contract(cid: str) -> bool:
    existed = False
    with _lock, _connect() as conn:
        cur = conn.execute("DELETE FROM contracts WHERE id = ?", (cid,))
        existed = cur.rowcount > 0
        conn.commit()
    for sub, ext in (
        ("analysis", "json"),
        ("contracts", "json"),
        ("ocr", "json"),
        ("chat", "jsonl"),
    ):
        p = _path(sub, f"{cid}.{ext}")
        if p.exists():
            existed = True
            try:
                p.unlink()
            except Exception:
                pass
    # rendered reports
    for fmt in ("html", "md", "json"):
        p = _path("reports", f"{cid}.{fmt}")
        if p.exists():
            try:
                p.unlink()
            except Exception:
                pass
    return existed


def wipe_all() -> bool:
    """Delete the entire data directory contents (all local data)."""
    with _lock:
        if config.DB_PATH.exists():
            try:
                config.DB_PATH.unlink()
            except Exception:
                pass
        for sub in config.SUBDIRS:
            d = config.DATA_DIR / sub
            if d.exists():
                for f in d.iterdir():
                    try:
                        if f.is_file():
                            f.unlink()
                    except Exception:
                        pass
    init_db()
    return True


# --------------------------------------------------------------------------
# Chat history
# --------------------------------------------------------------------------
def append_chat(cid: str, entry: dict) -> None:
    config.ensure_dirs()
    p = _path("chat", f"{cid}.jsonl")
    with p.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(entry, ensure_ascii=False) + "\n")


def read_chat(cid: str) -> list[dict]:
    p = _path("chat", f"{cid}.jsonl")
    if not p.exists():
        return []
    out = []
    for line in p.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            out.append(json.loads(line))
        except Exception:
            continue
    return out
