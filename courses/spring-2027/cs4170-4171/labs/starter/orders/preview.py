"""Write an offline UI snapshot to standard output."""

import argparse
from html import escape
from pathlib import Path
from string import Template

from api.order import Order, public_order


def render(order):
    template = Path(__file__).parent / "web" / "order.html"
    public_fields = public_order(order)
    fields = {name: escape(str(value), quote=True) for name, value in public_fields.items()}
    return Template(template.read_text(encoding="utf-8")).substitute(fields)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--units", type=int, required=True)
    args = parser.parse_args()
    if args.units < 0:
        parser.error("Stock must be nonnegative")
    print(render(Order("ORD-41", args.units, "maya@example.invalid")))
