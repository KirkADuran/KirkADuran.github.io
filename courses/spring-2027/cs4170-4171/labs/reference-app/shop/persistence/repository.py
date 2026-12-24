"""SQL for users, products, orders, and order events. Callers own the transaction."""

import sqlite3
from typing import Dict, Iterable, List, Optional

from shop.domain.models import Order, OrderLine, Product, User


def get_user(conn: sqlite3.Connection, user_id: str) -> Optional[User]:
    row = conn.execute("SELECT id, role, name, email FROM users WHERE id = ?", (user_id,)).fetchone()
    return User(row["id"], row["role"], row["name"], row["email"]) if row else None


def payment_token_for(conn: sqlite3.Connection, user_id: str) -> Optional[str]:
    """Kept apart from get_user so tokens never travel inside a User (R-10)."""
    row = conn.execute("SELECT payment_token FROM users WHERE id = ?", (user_id,)).fetchone()
    return row["payment_token"] if row else None


def _product(row: sqlite3.Row) -> Product:
    return Product(row["id"], row["name"], row["price_cents"], row["stock"])


def list_products(conn: sqlite3.Connection) -> List[Product]:
    return [_product(row) for row in conn.execute("SELECT * FROM products ORDER BY id")]


def get_product(conn: sqlite3.Connection, product_id: str) -> Optional[Product]:
    row = conn.execute("SELECT * FROM products WHERE id = ?", (product_id,)).fetchone()
    return _product(row) if row else None


def get_products(conn: sqlite3.Connection, product_ids: Iterable[str]) -> Dict[str, Product]:
    ids = sorted(set(product_ids))
    if not ids:
        return {}
    marks = ", ".join("?" for _ in ids)
    rows = conn.execute(f"SELECT * FROM products WHERE id IN ({marks})", ids)
    return {row["id"]: _product(row) for row in rows}


def adjust_stock(conn: sqlite3.Connection, product_id: str, delta: int) -> None:
    conn.execute("UPDATE products SET stock = stock + ? WHERE id = ?", (delta, product_id))


def next_order_id(conn: sqlite3.Connection) -> str:
    (count,) = conn.execute("SELECT COUNT(*) FROM orders").fetchone()
    return f"ORD-{1001 + count}"


def insert_order(conn: sqlite3.Connection, order: Order) -> None:
    conn.execute(
        "INSERT INTO orders (id, customer_id, status, charge_id, created_at) VALUES (?, ?, ?, ?, ?)",
        (order.id, order.customer_id, order.status, order.charge_id, order.created_at),
    )
    conn.executemany(
        "INSERT INTO order_lines VALUES (?, ?, ?, ?)",
        [(order.id, line.product_id, line.quantity, line.unit_price_cents) for line in order.lines],
    )


def get_order(conn: sqlite3.Connection, order_id: str) -> Optional[Order]:
    row = conn.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone()
    if row is None:
        return None
    lines = [
        OrderLine(line["product_id"], line["quantity"], line["unit_price_cents"])
        for line in conn.execute("SELECT * FROM order_lines WHERE order_id = ? ORDER BY rowid", (order_id,))
    ]
    return Order(row["id"], row["customer_id"], row["status"], lines, row["charge_id"], row["created_at"])


def order_ids(conn: sqlite3.Connection, customer_id: Optional[str] = None) -> List[str]:
    if customer_id is None:
        rows = conn.execute("SELECT id FROM orders ORDER BY created_at, id")
    else:
        rows = conn.execute("SELECT id FROM orders WHERE customer_id = ? ORDER BY created_at, id", (customer_id,))
    return [row["id"] for row in rows]


def set_status(conn: sqlite3.Connection, order_id: str, status: str, charge_id: Optional[str] = None) -> None:
    conn.execute(
        "UPDATE orders SET status = ?, charge_id = COALESCE(?, charge_id) WHERE id = ?",
        (status, charge_id, order_id),
    )


def record_event(
    conn: sqlite3.Connection,
    order_id: str,
    from_status: Optional[str],
    event: str,
    to_status: str,
    actor: str,
    at: str,
) -> None:
    conn.execute(
        "INSERT INTO order_events (order_id, from_status, event, to_status, actor, at) VALUES (?, ?, ?, ?, ?, ?)",
        (order_id, from_status, event, to_status, actor, at),
    )


def events_for(conn: sqlite3.Connection, order_id: str) -> List[Dict[str, Optional[str]]]:
    rows = conn.execute(
        "SELECT from_status, event, to_status, actor, at FROM order_events WHERE order_id = ? ORDER BY id",
        (order_id,),
    )
    return [dict(row) for row in rows]
