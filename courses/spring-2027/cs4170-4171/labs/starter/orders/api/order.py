"""Synthetic order data and the current public response contract."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Order:
    id: str
    units: int
    email: str


def public_order(order):
    return {"id": order.id}
