"""Render the shop page. The page calls the JSON API from the browser."""

from html import escape
from pathlib import Path
from string import Template
from typing import Sequence

from shop.domain.models import Product

TEMPLATE = Path(__file__).parent / "templates" / "shop.html"


def _row(product: Product) -> str:
    sold_out = product.stock == 0
    return (
        f'<tr data-product="{escape(product.id)}"><td>{escape(product.name)}</td>'
        f"<td>${product.price_cents / 100:.2f}</td><td>{product.stock}</td>"
        f'<td><input type="number" min="1" value="1" aria-label="Quantity of {escape(product.name)}"{" disabled" if sold_out else ""}></td>'
        f'<td><button type="button"{" disabled" if sold_out else ""}>{"Sold out" if sold_out else "Buy"}</button></td></tr>'
    )


def render_shop(products: Sequence[Product]) -> str:
    rows = "\n".join(_row(product) for product in products)
    return Template(TEMPLATE.read_text(encoding="utf-8")).substitute(rows=rows)
