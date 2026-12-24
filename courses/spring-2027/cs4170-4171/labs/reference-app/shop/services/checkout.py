"""Place an order.

Checkout runs the order rules and reserves stock inside one transaction, so two
simultaneous orders cannot both take the last unit (R-4). Payment is taken once,
after the reservation commits. A declined payment returns the stock and fails
the order (R-5, R-6).
"""

import sqlite3
from dataclasses import replace
from typing import Sequence

from shop.domain import rules, states
from shop.domain.models import Order, OrderLine, User
from shop.payments.gateway import PaymentGateway
from shop.persistence import db, repository
from shop.services import lifecycle
from shop.services.errors import Forbidden, PaymentFailed, RuleViolation


def place_order(conn: sqlite3.Connection, gateway: PaymentGateway, customer: User, lines: Sequence[OrderLine]) -> Order:
    """Reserve stock, charge the customer, and return the paid order.

    Raises RuleViolation if any rule fails (nothing is reserved or charged),
    PaymentFailed if the charge is declined (the order is kept as failed), and
    Forbidden for staff accounts, which cannot buy.
    """
    if customer.is_staff:
        raise Forbidden("staff accounts cannot place orders")

    with db.transaction(conn):
        products = repository.get_products(conn, [line.product_id for line in lines])
        context = rules.RuleContext(customer=customer, lines=tuple(lines), products=products)
        violations = rules.evaluate(context)
        if violations:
            raise RuleViolation(violations)
        priced = [replace(line, unit_price_cents=products[line.product_id].price_cents) for line in lines]
        for line in priced:
            repository.adjust_stock(conn, line.product_id, -line.quantity)
        order = Order(repository.next_order_id(conn), customer.id, states.INITIAL, priced, created_at=lifecycle.now())
        repository.insert_order(conn, order)
        lifecycle.record_creation(conn, order.id, customer.id)

    token = repository.payment_token_for(conn, customer.id) or ""
    result = gateway.charge(token, order.total_cents, order.id)

    with db.transaction(conn):
        if result.ok:
            return lifecycle.advance(conn, order.id, "pay", "payments", charge_id=result.charge_id)
        for line in priced:
            repository.adjust_stock(conn, line.product_id, line.quantity)
        failed = lifecycle.advance(conn, order.id, "decline", "payments")
    raise PaymentFailed(failed, result.reason)
