"""Deliver queued messages. `send` is the transport, injected by the caller."""
from .. import config
from ..repo import outbox as outbox_repo


def deliver_pending(conn, send):
    sent = 0
    for message in outbox_repo.pending(conn, config.OUTBOX_MAX_ATTEMPTS):
        try:
            send(message["recipient"], message["body"])
        except Exception:
            outbox_repo.bump_attempts(conn, message["id"])
            continue
        outbox_repo.mark_sent(conn, message["id"])
        sent += 1
    return sent
