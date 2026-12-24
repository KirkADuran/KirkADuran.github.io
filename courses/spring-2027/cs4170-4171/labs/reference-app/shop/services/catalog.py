"""Products and stock."""

import sqlite3
from typing import List

from shop.domain.models import Product, User
from shop.persistence import db, repository
from shop.services.errors import Forbidden, NotFound

MAX_RESTOCK = 500


def list_products(conn: sqlite3.Connection) -> List[Product]:
    return repository.list_products(conn)


def restock(conn: sqlite3.Connection, user: User, product_id: str, quantity: int) -> Product:
    """Add stock for a product. Staff only (R-7).

    Raises ValueError when quantity is not positive. Quantities above 500 are
    rejected as likely typos; split a larger delivery into several restocks.
    """
    if not user.is_staff:
        raise Forbidden("only staff can restock")
    if quantity <= 0:
        raise ValueError("restock quantity must be positive")
    if quantity > MAX_RESTOCK:
        raise ValueError(f"restock quantity above {MAX_RESTOCK}; split the delivery")
    with db.transaction(conn):
        if repository.get_product(conn, product_id) is None:
            raise NotFound(product_id)
        repository.adjust_stock(conn, product_id, quantity)
        product = repository.get_product(conn, product_id)
    assert product is not None
    return product
