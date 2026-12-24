"""Warehouse steps after payment. Staff only (R-7). Order of steps: R-8."""

import sqlite3

from shop.domain.models import Order, User
from shop.persistence import db
from shop.services import lifecycle
from shop.services.errors import Forbidden


def _require_staff(user: User) -> None:
    if not user.is_staff:
        raise Forbidden("only staff can change fulfilment status")


def pack(conn: sqlite3.Connection, user: User, order_id: str) -> Order:
    _require_staff(user)
    with db.transaction(conn):
        return lifecycle.advance(conn, order_id, "pack", user.id)


def ship(conn: sqlite3.Connection, user: User, order_id: str) -> Order:
    _require_staff(user)
    with db.transaction(conn):
        return lifecycle.advance(conn, order_id, "ship", user.id)


def deliver(conn: sqlite3.Connection, user: User, order_id: str) -> Order:
    _require_staff(user)
    with db.transaction(conn):
        return lifecycle.advance(conn, order_id, "deliver", user.id)
