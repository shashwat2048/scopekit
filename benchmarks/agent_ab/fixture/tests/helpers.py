from orderdesk import db, seed

ALICE = {"id": 1, "role": "customer"}
BOB = {"id": 2, "role": "customer"}
SAM = {"id": 3, "role": "staff"}


def demo_db():
    return seed.load_demo(db.init(db.connect()))
