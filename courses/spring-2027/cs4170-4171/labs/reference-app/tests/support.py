"""Shared test setup: a seeded database and the sample identities."""

import sqlite3
import tempfile
from pathlib import Path
from typing import Tuple

from shop.domain.models import User
from shop.persistence import db, repository


def fresh_db(path: str = ":memory:") -> sqlite3.Connection:
    conn = db.connect(path)
    db.init(conn)
    db.seed(conn)
    return conn


def file_db() -> Tuple[str, tempfile.TemporaryDirectory]:
    """A seeded database file, for tests that need several connections."""
    folder = tempfile.TemporaryDirectory()
    path = str(Path(folder.name) / "shop.db")
    fresh_db(path).close()
    return path, folder


def user(conn: sqlite3.Connection, user_id: str) -> User:
    found = repository.get_user(conn, user_id)
    assert found is not None, user_id
    return found


def stock(conn: sqlite3.Connection, product_id: str) -> int:
    product = repository.get_product(conn, product_id)
    assert product is not None, product_id
    return product.stock
