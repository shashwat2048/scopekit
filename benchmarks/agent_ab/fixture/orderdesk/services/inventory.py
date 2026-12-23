"""Stock reservations."""
from ..errors import NotFound, OutOfStock, ValidationError
from ..repo import inventory as inventory_repo


def reserve(conn, product_id, qty=1):
    """Take qty units of a product out of available stock."""
    if qty < 1:
        raise ValidationError("Quantity must be positive")
    available = inventory_repo.get_available(conn, product_id)
    if available is None:
        raise NotFound("No stock record for product")
    if available < qty:
        raise OutOfStock("Not enough stock")
    inventory_repo.set_available(conn, product_id, available - qty)
    return available - qty


def release(conn, product_id, qty=1):
    """Put units back, for example when an order is cancelled."""
    if qty < 1:
        raise ValidationError("Quantity must be positive")
    available = inventory_repo.get_available(conn, product_id)
    if available is None:
        raise NotFound("No stock record for product")
    inventory_repo.set_available(conn, product_id, available + qty)
    return available + qty
