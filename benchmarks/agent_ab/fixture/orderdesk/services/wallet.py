"""Store credit. Every change to a balance has a wallet_entries row."""
from ..errors import NotFound, ValidationError
from ..repo import customers as customers_repo
from ..repo import wallet as wallet_repo


def credit(conn, customer_id, amount_cents, reason, ref=None):
    if amount_cents <= 0:
        raise ValidationError("Credit must be positive")
    if customers_repo.get(conn, customer_id) is None:
        raise NotFound("Unknown customer")
    wallet_repo.add_entry(conn, customer_id, amount_cents, reason, ref)
    customers_repo.adjust_wallet(conn, customer_id, amount_cents)
    return balance(conn, customer_id)


def balance(conn, customer_id):
    customer = customers_repo.get(conn, customer_id)
    if customer is None:
        raise NotFound("Unknown customer")
    return customer["wallet_cents"]
