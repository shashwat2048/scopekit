# Orderdesk

A small order service for a bookshop: catalog, checkout, payments, store-credit wallet and
payment-provider webhooks. Standard library only, Python 3.10+.

- `orderdesk/api` routes requests in process. There is no HTTP server here; the gateway
  calls `orderdesk.api.dispatch(conn, method, path, ...)` and gets `(status, body)` back.
- `orderdesk/services` holds the business rules. `orderdesk/repo` holds the SQL.
- Checkout and webhook workers are separate processes that share one SQLite file.
- Money is always integer cents.

Run the tests with `python3 -m unittest discover -s tests` (or `make test`).
Webhook delivery rules are in [docs/webhooks.md](docs/webhooks.md).
