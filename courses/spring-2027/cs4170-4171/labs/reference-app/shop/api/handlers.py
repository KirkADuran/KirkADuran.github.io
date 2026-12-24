"""JSON API. Each handler calls one service and maps its errors to a status.

handle() takes the request parts and returns (status, body), so the tests can
call it directly without opening a socket. server.py wires it to HTTP.
Responses never include payment tokens, charge IDs, or email addresses (R-10).
"""

import re
import sqlite3
from typing import Any, Callable, Dict, List, Optional, Tuple

from shop.domain.models import Order, OrderLine, Product, User
from shop.domain.states import IllegalTransition
from shop.payments.gateway import PaymentGateway
from shop.services import catalog, checkout, fulfilment, orders
from shop.services.errors import Forbidden, NotFound, PaymentFailed, RuleViolation
from shop.services.users import find_user

Body = Dict[str, Any]
Response = Tuple[int, Body]


def product_json(product: Product) -> Body:
    return {"id": product.id, "name": product.name, "price_cents": product.price_cents, "stock": product.stock}


def order_json(order: Order) -> Body:
    return {
        "id": order.id,
        "status": order.status,
        "lines": [{"product_id": line.product_id, "quantity": line.quantity, "unit_price_cents": line.unit_price_cents} for line in order.lines],
        "total_cents": order.total_cents,
    }


def _parse_lines(body: Body) -> List[OrderLine]:
    raw = body.get("lines")
    if not isinstance(raw, list):
        raise ValueError("lines must be a list")
    lines = []
    for item in raw:
        if not isinstance(item, dict) or not isinstance(item.get("product_id"), str) or not isinstance(item.get("quantity"), int):
            raise ValueError("each line needs a product_id string and a quantity integer")
        lines.append(OrderLine(item["product_id"], item["quantity"]))
    return lines


class Api:
    def __init__(self, conn: sqlite3.Connection, gateway: PaymentGateway) -> None:
        self.conn = conn
        self.gateway = gateway
        self.routes: List[Tuple[str, "re.Pattern[str]", Callable[..., Response]]] = [
            ("GET", re.compile(r"/products"), self.get_products),
            ("POST", re.compile(r"/products/(?P<product_id>[\w-]+)/restock"), self.post_restock),
            ("GET", re.compile(r"/orders"), self.get_orders),
            ("POST", re.compile(r"/orders"), self.post_order),
            ("GET", re.compile(r"/orders/(?P<order_id>[\w-]+)"), self.get_order),
            ("POST", re.compile(r"/orders/(?P<order_id>[\w-]+)/(?P<step>pack|ship|deliver)"), self.post_step),
        ]

    def _route(self, method: str, path: str) -> Optional[Tuple[Callable[..., Response], Dict[str, str]]]:
        for route_method, pattern, handler in self.routes:
            match = pattern.fullmatch(path)
            if match and route_method == method:
                return handler, match.groupdict()
        return None

    def handle(self, method: str, path: str, user_id: Optional[str], body: Optional[Body] = None) -> Response:
        route = self._route(method, path)
        if route is None:
            return 404, {"error": "no such endpoint"}
        handler, params = route
        user = find_user(self.conn, user_id) if user_id else None
        if user is None:
            return 401, {"error": "unknown user; send X-Shop-User"}
        try:
            return handler(user, body or {}, **params)
        except RuleViolation as err:
            return 422, {"error": "order rejected", "violations": [{"rule": v.rule, "product_id": v.product_id, "message": v.message} for v in err.violations]}
        except PaymentFailed as err:
            return 402, {"error": "payment declined", "order": order_json(err.order)}
        except Forbidden as err:
            return 403, {"error": str(err)}
        except NotFound:
            return 404, {"error": "not found"}
        except IllegalTransition as err:
            return 409, {"error": str(err)}
        except ValueError as err:
            return 400, {"error": str(err)}

    def get_products(self, user: User, body: Body) -> Response:
        return 200, {"products": [product_json(p) for p in catalog.list_products(self.conn)]}

    def post_restock(self, user: User, body: Body, product_id: str) -> Response:
        quantity = body.get("quantity")
        if not isinstance(quantity, int):
            raise ValueError("quantity must be an integer")
        return 200, product_json(catalog.restock(self.conn, user, product_id, quantity))

    def get_orders(self, user: User, body: Body) -> Response:
        return 200, {"orders": [order_json(o) for o in orders.list_orders_for(self.conn, user)]}

    def post_order(self, user: User, body: Body) -> Response:
        order = checkout.place_order(self.conn, self.gateway, user, _parse_lines(body))
        return 201, order_json(order)

    def get_order(self, user: User, body: Body, order_id: str) -> Response:
        return 200, order_json(orders.get_order_for(self.conn, user, order_id))

    def post_step(self, user: User, body: Body, order_id: str, step: str) -> Response:
        action = {"pack": fulfilment.pack, "ship": fulfilment.ship, "deliver": fulfilment.deliver}[step]
        return 200, order_json(action(self.conn, user, order_id))
