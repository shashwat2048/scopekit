"""Who may do what. An actor is {"id": customer_id, "role": role} or None."""
from ..errors import Forbidden, Unauthorized

STAFF_ROLES = {"staff", "admin"}


def require(actor):
    if not actor or "id" not in actor:
        raise Unauthorized("Sign in first")
    return actor


def is_staff(actor):
    return bool(actor) and actor.get("role") in STAFF_ROLES


def require_staff(actor):
    require(actor)
    if not is_staff(actor):
        raise Forbidden("Staff only")
    return actor


def require_owner_or_staff(actor, owner_id):
    require(actor)
    if actor["id"] != owner_id and not is_staff(actor):
        raise Forbidden("Not your resource")
    return actor
