"""Move an order through its lifecycle and record every transition.

Every service that changes an order's status goes through advance(), so the
order_events table and the SHOP_TRACE file see the same transitions.
"""

import sqlite3
from datetime import datetime, timezone
from typing import Optional

from shop.domain import states
from shop.domain.models import Order
from shop.observability import trace
from shop.persistence import repository
from shop.services.errors import NotFound


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


def _record(conn: sqlite3.Connection, order_id: str, from_status: Optional[str], event: str, to_status: str, actor: str) -> None:
    at = now()
    repository.record_event(conn, order_id, from_status, event, to_status, actor, at)
    trace.record({"order": order_id, "from": from_status, "event": event, "to": to_status, "actor": actor, "at": at})


def record_creation(conn: sqlite3.Connection, order_id: str, actor: str) -> None:
    """The first event of every order: no previous status, event "place"."""
    _record(conn, order_id, None, "place", states.INITIAL, actor)


def advance(conn: sqlite3.Connection, order_id: str, event: str, actor: str, charge_id: Optional[str] = None) -> Order:
    """Apply `event` to the order. Call inside a transaction."""
    order = repository.get_order(conn, order_id)
    if order is None:
        raise NotFound(order_id)
    new_status = states.next_status(order.status, event)
    repository.set_status(conn, order_id, new_status, charge_id)
    _record(conn, order_id, order.status, event, new_status, actor)
    order.status = new_status
    if charge_id is not None:
        order.charge_id = charge_id
    return order
