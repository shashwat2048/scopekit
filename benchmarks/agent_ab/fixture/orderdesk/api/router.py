"""In-process request routing. There is no HTTP server: callers use dispatch()."""
import re
from dataclasses import dataclass, field

from ..errors import AppError

ROUTES = []


@dataclass
class Request:
    conn: object
    body: dict = field(default_factory=dict)
    actor: dict | None = None
    params: dict = field(default_factory=dict)
    args: dict = field(default_factory=dict)


def route(method, pattern):
    def register(handler):
        ROUTES.append((method, re.compile("^" + pattern + "$"), handler))
        return handler
    return register


def dispatch(conn, method, path, body=None, actor=None, params=None):
    """Return (status, body) for a request. Errors use {"error": {"code", "message"}}."""
    for route_method, pattern, handler in ROUTES:
        if route_method != method:
            continue
        match = pattern.match(path)
        if match is None:
            continue
        request = Request(conn, body or {}, actor, params or {}, match.groupdict())
        try:
            return handler(request)
        except AppError as error:
            return error.status, {"error": {"code": error.code, "message": str(error)}}
    return 404, {"error": {"code": "not_found", "message": f"No route for {method} {path}"}}
