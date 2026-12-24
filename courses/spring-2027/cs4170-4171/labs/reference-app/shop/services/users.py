"""Look up the user behind a request. The lab uses synthetic test identities
passed in the X-Shop-User header; there are no passwords."""

import sqlite3
from typing import Optional

from shop.domain.models import User
from shop.persistence import repository


def find_user(conn: sqlite3.Connection, user_id: str) -> Optional[User]:
    return repository.get_user(conn, user_id)
