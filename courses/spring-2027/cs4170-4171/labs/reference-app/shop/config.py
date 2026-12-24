"""Settings for the reference shop. The tests rely on these defaults."""

import os

DB_PATH = os.environ.get("SHOP_DB", "shop.db")

# R-3: a single order may contain at most this many units of one product.
MAX_UNITS_PER_ORDER = 10
