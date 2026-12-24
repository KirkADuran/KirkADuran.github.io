"""SQLite connections, the schema, transactions, and sample data."""

import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

SCHEMA = Path(__file__).with_name("schema.sql")

SAMPLE_USERS = [
    # id, role, name, email, payment token (synthetic; tok_decline always fails)
    ("C-1001", "customer", "Maya", "maya@example.invalid", "tok_maya"),
    ("C-1002", "customer", "Sam", "sam@example.invalid", "tok_sam"),
    ("C-1003", "customer", "Lee", "lee@example.invalid", "tok_decline"),
    ("ops-ana", "staff", "Ana", "ana@shop.example", None),
]

SAMPLE_PRODUCTS = [
    ("P-100", "Portable projector", 12900, 5),
    ("P-200", "HDMI cable", 1500, 40),
    ("P-300", "Projector screen", 8900, 3),
    ("P-400", "Limited edition remote", 4900, 8),
]


def connect(path: str) -> sqlite3.Connection:
    """Open a connection in autocommit mode. Use transaction() to group writes."""
    conn = sqlite3.connect(path, timeout=5.0, isolation_level=None, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init(conn: sqlite3.Connection) -> None:
    conn.executescript(SCHEMA.read_text(encoding="utf-8"))


@contextmanager
def transaction(conn: sqlite3.Connection) -> Iterator[sqlite3.Connection]:
    """BEGIN IMMEDIATE takes the write lock at the start, so a concurrent
    checkout waits instead of reading stock that is about to change."""
    conn.execute("BEGIN IMMEDIATE")
    try:
        yield conn
    except BaseException:
        conn.execute("ROLLBACK")
        raise
    conn.execute("COMMIT")


def seed(conn: sqlite3.Connection) -> None:
    with transaction(conn):
        conn.executemany("INSERT OR IGNORE INTO users VALUES (?, ?, ?, ?, ?)", SAMPLE_USERS)
        conn.executemany("INSERT OR IGNORE INTO products VALUES (?, ?, ?, ?)", SAMPLE_PRODUCTS)
