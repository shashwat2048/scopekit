"""JSON API used by web/app.js. Run `python3 -m studio.api studio.sqlite` to serve the page."""
import json
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

from studio import booking, credits, db
from studio.errors import NotFound, StudioError

WEB = Path(__file__).resolve().parents[1] / "web"


def handle(conn, method, path, body=None):
    """Return (status, payload) for one API request."""
    parts = path.split("?")[0].strip("/").split("/")
    try:
        if method == "GET" and parts[:2] == ["api", "members"]:
            member_id = int(parts[2])
            rows = conn.execute("SELECT id, title, spots_left FROM classes ORDER BY id").fetchall()
            return 200, {"credits": credits.balance(conn, member_id), "classes": [dict(r) for r in rows]}
        if method == "POST" and parts == ["api", "bookings"]:
            return 201, {"id": booking.book(conn, body["member_id"], body["class_id"])}
        if method == "DELETE" and parts[:2] == ["api", "bookings"]:
            booking.cancel(conn, int(parts[2]))
            return 200, {"ok": True}
    except NotFound as error:
        return 404, {"error": str(error)}
    except StudioError as error:
        return 409, {"error": f"{type(error).__name__}: {error}"}
    return 404, {"error": "not found"}


class Handler(BaseHTTPRequestHandler):
    path_to_db = "studio.sqlite"

    def respond(self):
        if self.path.startswith("/api/"):
            length = int(self.headers.get("Content-Length") or 0)
            body = json.loads(self.rfile.read(length)) if length else None
            conn = db.connect(self.path_to_db)
            try:
                status, payload = handle(conn, self.command, self.path, body)
            finally:
                conn.close()
            data, kind = json.dumps(payload).encode(), "application/json"
        else:
            name = {"/": "index.html", "/app.js": "app.js"}.get(self.path)
            status, data, kind = (200, (WEB / name).read_bytes(), "text/javascript" if name.endswith("js") else "text/html") \
                if name else (404, b"", "text/plain")
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.end_headers()
        self.wfile.write(data)

    do_GET = do_POST = do_DELETE = respond


if __name__ == "__main__":
    Handler.path_to_db = sys.argv[1]
    HTTPServer(("127.0.0.1", 8000), Handler).serve_forever()
