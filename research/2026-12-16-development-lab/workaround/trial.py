"""Constructed example. One order, one required job, at most one retry."""
from contextlib import closing
import sqlite3


class Interrupted(Exception):
    pass


def submit(db, atomic, repair, fault=None):
    # Autocommit leaves the first write visible if the second never happens.
    with db:
        if atomic:
            db.execute("BEGIN")
        new = db.execute("INSERT OR IGNORE INTO orders VALUES (1)").rowcount
        if fault == "gap":
            raise Interrupted
        if new or repair == "always":
            db.execute("INSERT INTO jobs VALUES (1, 0)")
        elif repair == "missing":
            db.execute("""INSERT INTO jobs SELECT 1, 0 WHERE NOT EXISTS
                          (SELECT 1 FROM jobs WHERE order_id = 1)""")
    if fault == "ack":
        raise Interrupted


def run(atomic, repair, case):
    with closing(sqlite3.connect(":memory:", isolation_level=None)) as db:
        db.executescript("""
            CREATE TABLE orders(id INTEGER PRIMARY KEY);
            CREATE TABLE jobs(order_id REFERENCES orders, done INTEGER);
        """)
        db.execute("PRAGMA foreign_keys = ON")
        delivered = 0
        try:
            # 'upgrade' starts with the same legacy write for all candidates.
            if case == "upgrade":
                submit(db, False, "off", "gap")
            else:
                submit(db, atomic, repair, "ack" if case in ("done", "pruned") else case)
        except Interrupted:
            if case in ("done", "pruned"):
                delivered = db.execute("UPDATE jobs SET done = 1").rowcount
                if case == "pruned":
                    db.execute("DELETE FROM jobs WHERE done = 1")
            before = db.execute("""SELECT (SELECT count(*) FROM orders),
                                          (SELECT count(*) FROM jobs)""").fetchone()
            submit(db, atomic, repair)
        else:
            before = None
        assert db.execute("SELECT * FROM orders").fetchall() == [(1,)]
        pending = db.execute("SELECT count(*) FROM jobs WHERE done = 0").fetchone()[0]
        return delivered + pending, before


columns = {
    "neither": (False, "off"),
    "requeue": (False, "always"),
    "atomic": (True, "off"),
    "both": (True, "always"),
    "guarded": (True, "missing"),
}
# Expected observed counts, including deliberate failures of the one-job rule.
expected = {
    "normal":  [1, 1, 1, 1, 1],
    "gap":     [0, 1, 1, 1, 1],
    "ack":     [1, 2, 1, 2, 1],
    "upgrade": [0, 1, 0, 1, 1],
    "done":    [1, 2, 1, 2, 1],
    "pruned":  [1, 2, 1, 2, 2],
}


if __name__ == "__main__":
    print("Jobs delivered + pending after successful return (target 1)")
    print("case    ", "".join(f"{name:>9}" for name in columns))
    observations = {}
    for case, prediction in expected.items():
        observations[case] = [run(*options, case) for options in columns.values()]
        counts = [n for n, state in observations[case]]
        print(f"{case:8}", "".join(f"{n:9}" for n in counts))
        assert counts == prediction
    print("\nBefore retry (orders, retained jobs) with atomic writes and guarded repair")
    for case in expected:
        print(f"{case:8}", observations[case][-1][1])
    assert observations["upgrade"][-1][1] == observations["pruned"][-1][1] == (1, 0)
