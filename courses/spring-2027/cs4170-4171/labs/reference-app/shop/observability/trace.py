"""Append order transitions to a JSON Lines file when SHOP_TRACE names one.

Each line is one transition: order, from, event, to, actor, at. Running the
tests or scripts/simulate.py with SHOP_TRACE set produces an execution trace.
"""

import json
import os
import threading
from typing import Dict, Optional

_lock = threading.Lock()


def record(event: Dict[str, Optional[str]]) -> None:
    path = os.environ.get("SHOP_TRACE")
    if not path:
        return
    with _lock, open(path, "a", encoding="utf-8") as out:
        out.write(json.dumps(event, sort_keys=True) + "\n")
