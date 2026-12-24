"""Checks an order must pass before checkout reserves stock.

To add a rule, write a class with a `name` and a `check(context)` method that
returns a list of Violations, then add an instance to DEFAULT_RULES. Rules see
only the RuleContext: they never query the database or call payments. The
checkout service builds the context inside its transaction, so a rule sees the
same stock the reservation will use. MaxUnitsPerOrder is a small example to copy.
"""

from collections import Counter
from dataclasses import dataclass
from typing import Dict, List, Optional, Protocol, Sequence

from shop.config import MAX_UNITS_PER_ORDER
from shop.domain.models import OrderLine, Product, User


@dataclass(frozen=True)
class Violation:
    rule: str
    product_id: Optional[str]
    message: str


@dataclass(frozen=True)
class RuleContext:
    customer: User
    lines: Sequence[OrderLine]
    products: Dict[str, Product]  # current rows for the products named in the order


class Rule(Protocol):
    name: str

    def check(self, context: RuleContext) -> List[Violation]: ...


def units_by_product(lines: Sequence[OrderLine]) -> Dict[str, int]:
    """Total quantity per product. An order may name a product on several lines."""
    totals: Counter[str] = Counter()
    for line in lines:
        totals[line.product_id] += line.quantity
    return dict(totals)


class NonEmptyOrder:
    name = "non-empty-order"

    def check(self, context: RuleContext) -> List[Violation]:
        if not context.lines:
            return [Violation(self.name, None, "An order needs at least one line.")]
        return [
            Violation(self.name, line.product_id, "Each line needs a quantity of at least 1.")
            for line in context.lines
            if line.quantity < 1
        ]


class KnownProducts:
    name = "known-products"

    def check(self, context: RuleContext) -> List[Violation]:
        return [
            Violation(self.name, product_id, f"There is no product {product_id}.")
            for product_id in units_by_product(context.lines)
            if product_id not in context.products
        ]


class MaxUnitsPerOrder:
    """R-3: at most `limit` units of one product in a single order."""

    name = "max-units-per-order"

    def __init__(self, limit: int) -> None:
        self.limit = limit

    def check(self, context: RuleContext) -> List[Violation]:
        return [
            Violation(self.name, product_id, f"An order can include at most {self.limit} units of {product_id}.")
            for product_id, units in units_by_product(context.lines).items()
            if units > self.limit
        ]


class StockAvailable:
    """R-4: an order succeeds only if every product has enough stock."""

    name = "stock-available"

    def check(self, context: RuleContext) -> List[Violation]:
        violations = []
        for product_id, units in units_by_product(context.lines).items():
            product = context.products.get(product_id)
            if product is not None and units > product.stock:
                violations.append(Violation(self.name, product_id, f"Only {product.stock} of {product_id} left."))
        return violations


DEFAULT_RULES: List[Rule] = [
    NonEmptyOrder(),
    KnownProducts(),
    MaxUnitsPerOrder(MAX_UNITS_PER_ORDER),
    StockAvailable(),
]


def evaluate(context: RuleContext, rules: Sequence[Rule] = DEFAULT_RULES) -> List[Violation]:
    violations: List[Violation] = []
    for rule in rules:
        violations.extend(rule.check(context))
    return violations
