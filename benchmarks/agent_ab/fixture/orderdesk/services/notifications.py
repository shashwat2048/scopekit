"""Messages are queued in the outbox table and sent later by workers/outbox.py."""
from ..repo import outbox as outbox_repo


def enqueue(conn, kind, recipient, body):
    return outbox_repo.add(conn, kind, recipient, body)
