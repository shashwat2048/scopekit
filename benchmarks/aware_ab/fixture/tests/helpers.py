from studio import db


def demo():
    conn = db.init(db.connect(":memory:"))
    conn.executemany("INSERT INTO members VALUES (?, ?, ?)", [(1, "Asha", 5), (2, "Ben", 5), (3, "Cy", 0)])
    conn.executemany("INSERT INTO classes VALUES (?, ?, ?, ?)",
                     [(1, "Yoga", 10, 10), (2, "Spin", 1, 1), (3, "Barre", 8, 8)])
    return conn
