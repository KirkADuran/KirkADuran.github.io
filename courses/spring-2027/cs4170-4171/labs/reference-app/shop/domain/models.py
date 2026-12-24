"""Plain records shared by every layer. Nothing here touches storage."""

from dataclasses import dataclass, field
from typing import List, Optional

CUSTOMER = "customer"
STAFF = "staff"


@dataclass(frozen=True)
class User:
    id: str
    role: str
    name: str
    email: str

    @property
    def is_staff(self) -> bool:
        return self.role == STAFF


@dataclass(frozen=True)
class Product:
    id: str
    name: str
    price_cents: int
    stock: int


@dataclass(frozen=True)
class OrderLine:
    product_id: str
    quantity: int
    unit_price_cents: int = 0


@dataclass
class Order:
    id: str
    customer_id: str
    status: str
    lines: List[OrderLine] = field(default_factory=list)
    charge_id: Optional[str] = None
    created_at: str = ""

    @property
    def total_cents(self) -> int:
        return sum(line.quantity * line.unit_price_cents for line in self.lines)
