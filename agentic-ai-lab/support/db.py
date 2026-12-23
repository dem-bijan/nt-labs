"""SQLite storage: orders, conversation turns and review cases."""

from __future__ import annotations

import json
import math
import os
import sqlite3
from datetime import UTC, datetime
from pathlib import Path

DB_PATH = Path(os.environ.get("SUPPORT_DB", Path(__file__).resolve().parent.parent / "data" / "support.db"))

CUSTOMERS = {"A": "Fatima", "B": "Ahmed"}

SEED_ORDERS = [
    ("A101", "A", "shipped", 2),
    ("B202", "B", "processing", None),
]

SCHEMA = """
CREATE TABLE IF NOT EXISTS orders (
    order_id   TEXT PRIMARY KEY,
    customer   TEXT NOT NULL CHECK (customer IN ('A', 'B')),
    status     TEXT NOT NULL,
    eta_days   INTEGER
);

CREATE TABLE IF NOT EXISTS turns (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    customer   TEXT NOT NULL CHECK (customer IN ('A', 'B')),
    event_id   TEXT NOT NULL,
    question   TEXT NOT NULL,
    reply      TEXT NOT NULL,
    created_at TEXT NOT NULL,
    embedding  TEXT,                       -- JSON list of floats (all-minilm, 384 dims)
    UNIQUE (customer, event_id)            -- a retried event never writes a second turn
);
CREATE INDEX IF NOT EXISTS turns_by_customer ON turns (customer, id);

CREATE TABLE IF NOT EXISTS cases (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    reference   TEXT UNIQUE,
    customer    TEXT NOT NULL CHECK (customer IN ('A', 'B')),
    event_id    TEXT NOT NULL,
    status      TEXT NOT NULL DEFAULT 'pending_staff_review',
    frustration TEXT,                      -- Assignment 2: low / medium / high
    summary     TEXT,                      -- Assignment 2: one-line ticket summary
    created_at  TEXT NOT NULL,
    UNIQUE (customer, event_id)            -- a retried event never opens a second case
);
"""


def now() -> str:
    return datetime.now(UTC).isoformat(timespec="seconds")


def connect(path: Path | str | None = None) -> sqlite3.Connection:
    path = Path(path or DB_PATH)
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    return conn


def init_db(conn: sqlite3.Connection) -> None:
    conn.executescript(SCHEMA)
    conn.executemany(
        "INSERT OR IGNORE INTO orders (order_id, customer, status, eta_days) VALUES (?, ?, ?, ?)",
        SEED_ORDERS,
    )
    conn.commit()


def check_customer(customer: str) -> str:
    if customer not in CUSTOMERS:
        raise ValueError("customer must be 'A' or 'B'")
    return customer



def order_status(conn: sqlite3.Connection, customer: str, order_id: str) -> str:
    """Status text for the owner of the order, otherwise exactly 'Unavailable'."""
    check_customer(customer)
    row = conn.execute(
        "SELECT status, eta_days FROM orders WHERE order_id = ? AND customer = ?",
        (order_id.strip().upper(), customer),
    ).fetchone()
    if row is None:
        return "Unavailable"
    if row["status"] == "shipped" and row["eta_days"]:
        days = "two" if row["eta_days"] == 2 else str(row["eta_days"])
        return f"Order {order_id.upper()}: shipped, expected in {days} days."
    return f"Order {order_id.upper()}: {row['status']}."



def cosine(a: list[float], b: list[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b, strict=False))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    return dot / (na * nb) if na and nb else 0.0


def store_turn(conn, customer, event_id, question, reply, embedding) -> tuple[bool, int]:
    """Insert one turn. Returns (created, turn_id); a retry returns the existing row."""
    check_customer(customer)
    cur = conn.execute(
        "INSERT OR IGNORE INTO turns (customer, event_id, question, reply, created_at, embedding)"
        " VALUES (?, ?, ?, ?, ?, ?)",
        (customer, event_id, question, reply, now(), json.dumps(embedding) if embedding else None),
    )
    conn.commit()
    row = conn.execute(
        "SELECT id FROM turns WHERE customer = ? AND event_id = ?", (customer, event_id)
    ).fetchone()
    return cur.rowcount == 1, row["id"]


def turns_for(conn, customer: str) -> list[sqlite3.Row]:
    """All turns of one customer, oldest first."""
    check_customer(customer)
    return conn.execute(
        "SELECT id, event_id, question, reply, created_at, embedding FROM turns"
        " WHERE customer = ? ORDER BY id",
        (customer,),
    ).fetchall()


def select_recent(rows, k: int = 2):
    return list(rows[-k:])


def select_semantic(rows, query_vec: list[float] | None):
    """Closest past turn by cosine similarity, plus the latest turn, without duplicates."""
    if not rows:
        return []
    picked = []
    if query_vec:
        scored = [
            (cosine(query_vec, json.loads(r["embedding"])), r) for r in rows if r["embedding"]
        ]
        if scored:
            picked.append(max(scored, key=lambda s: s[0])[1])
    latest = rows[-1]
    if all(p["id"] != latest["id"] for p in picked):
        picked.append(latest)
    return sorted(picked, key=lambda r: r["id"])


def format_turns(rows) -> str:
    if not rows:
        return "No previous conversation for this customer."
    return "\n".join(f"[{r['created_at']}] Customer: {r['question']} | Support: {r['reply']}" for r in rows)



def open_case(conn, customer, event_id, frustration=None, summary=None) -> tuple[bool, str]:
    """Create the case for (customer, event), or return the existing one on a replay."""
    check_customer(customer)
    find = "SELECT id, reference FROM cases WHERE customer = ? AND event_id = ?"
    row = conn.execute(find, (customer, event_id)).fetchone()
    created = False
    if row is None:
        cur = conn.execute(
            "INSERT OR IGNORE INTO cases (customer, event_id, frustration, summary, created_at)"
            " VALUES (?, ?, ?, ?, ?)",
            (customer, event_id, frustration, summary, now()),
        )
        created = cur.rowcount == 1
        row = conn.execute(find, (customer, event_id)).fetchone()
    if row["reference"] is None:
        ref = f"CASE-{row['id']:05d}"
        conn.execute("UPDATE cases SET reference = ? WHERE id = ?", (ref, row["id"]))
        conn.commit()
        return created, ref
    conn.commit()
    return created, row["reference"]


def count_cases(conn, customer: str, event_id: str) -> int:
    return conn.execute(
        "SELECT COUNT(*) FROM cases WHERE customer = ? AND event_id = ?", (customer, event_id)
    ).fetchone()[0]
