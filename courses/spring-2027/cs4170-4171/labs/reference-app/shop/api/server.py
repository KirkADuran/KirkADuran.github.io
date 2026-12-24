"""Serve the JSON API and the shop page over HTTP on localhost.

Each request opens its own database connection, so simultaneous requests
exercise the same locking as production would.
"""

import json
import sqlite3
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any, Callable, Dict, Optional, Tuple

from shop.api.handlers import Api
from shop.payments.gateway import PaymentGateway
from shop.services import catalog
from shop.web.pages import render_shop

Connect = Callable[[], sqlite3.Connection]


def make_handler(connect: Connect, gateway: PaymentGateway) -> type:
    class Handler(BaseHTTPRequestHandler):
        def _send(self, status: int, payload: bytes, content_type: str) -> None:
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)

        def _dispatch(self, method: str) -> None:
            conn = connect()
            try:
                if method == "GET" and self.path == "/":
                    page = render_shop(catalog.list_products(conn))
                    self._send(200, page.encode("utf-8"), "text/html; charset=utf-8")
                    return
                status, body = self._call(conn, method)
                self._send(status, json.dumps(body).encode("utf-8"), "application/json")
            finally:
                conn.close()

        def _call(self, conn: sqlite3.Connection, method: str) -> Tuple[int, Dict[str, Any]]:
            body: Optional[Dict[str, Any]] = None
            length = int(self.headers.get("Content-Length") or 0)
            if length:
                try:
                    body = json.loads(self.rfile.read(length))
                except json.JSONDecodeError:
                    return 400, {"error": "body must be JSON"}
            return Api(conn, gateway).handle(method, self.path, self.headers.get("X-Shop-User"), body)

        def do_GET(self) -> None:
            self._dispatch("GET")

        def do_POST(self) -> None:
            self._dispatch("POST")

    return Handler


def serve(connect: Connect, gateway: PaymentGateway, port: int) -> None:
    """`connect` opens a fresh connection per request. shop/__main__.py supplies it."""
    server = ThreadingHTTPServer(("127.0.0.1", port), make_handler(connect, gateway))
    print(f"Shop running at http://127.0.0.1:{port}/ (Ctrl-C stops it)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
