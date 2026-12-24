"""Order lifecycle: the states an order can be in and the events that move it.

The transition table is the single source of truth for what the services may
do to an order. docs/order-lifecycle.md describes the same lifecycle in prose.
"""

from typing import Dict, Tuple

PENDING = "pending"  # stock reserved, payment not yet confirmed
PAID = "paid"
FAILED = "failed"  # payment declined; final (R-6)
PACKED = "packed"
SHIPPED = "shipped"
DELIVERED = "delivered"  # final

INITIAL = PENDING

TRANSITIONS: Dict[Tuple[str, str], str] = {
    (PENDING, "pay"): PAID,
    (PENDING, "decline"): FAILED,
    (PAID, "pack"): PACKED,
    (PACKED, "ship"): SHIPPED,
    (SHIPPED, "deliver"): DELIVERED,
}


class IllegalTransition(Exception):
    def __init__(self, status: str, event: str) -> None:
        super().__init__(f"cannot {event} an order that is {status}")
        self.status = status
        self.event = event


def next_status(status: str, event: str) -> str:
    """Return the status that `event` moves an order to, or raise IllegalTransition."""
    try:
        return TRANSITIONS[(status, event)]
    except KeyError:
        raise IllegalTransition(status, event) from None
