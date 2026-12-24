"""Read orders on behalf of a user. Customers see only their own (R-9)."""

import sqlite3
from typing import List

from shop.domain.models import Order, User
from shop.persistence import repository
from shop.services.errors import NotFound


def get_order_for(conn: sqlite3.Connection, user: User, order_id: str) -> Order:
    order = repository.get_order(conn, order_id)
    # Another customer's order looks the same as a missing one.
    if order is None or (not user.is_staff and order.customer_id != user.id):
        raise NotFound(order_id)
    return order


def list_orders_for(conn: sqlite3.Connection, user: User) -> List[Order]:
    ids = repository.order_ids(conn, None if user.is_staff else user.id)
    return [order for order in (repository.get_order(conn, order_id) for order_id in ids) if order is not None]
