"""API layer. Importing the handler modules registers their routes."""
from . import handlers_admin, handlers_catalog, handlers_customers, handlers_orders, handlers_webhooks  # noqa: F401
from .router import dispatch  # noqa: F401
