"""Run constructed checks on fresh in-memory SQLite databases. No candidate builds."""
from contextlib import closing
from hashlib import sha256
import json
from pathlib import Path
import sqlite3

SCHEMA = Path(__file__).with_name("queue.sql").read_bytes()
READ = "SELECT id, label FROM jobs ORDER BY id"
INSERT = "INSERT INTO jobs(label) VALUES ('queued')"
# The same harness and runner are used throughout. Only compare within this run.
COMMON = ("source", "harness", "sqlite", "schema")
REQUIRES = {
    "display": COMMON + ("jobs",),
    "enqueue": COMMON + ("max_id", "sequence", "query_only"),
}


def prepare(db, case):
    db.executescript(SCHEMA.decode())
    retired = 255 if case in ("advanced", "missing") else 254
    db.execute("INSERT INTO jobs VALUES (?, 'old')", (retired,))
    db.execute("DELETE FROM jobs WHERE id = ?", (retired,))
    if case == "audit":
        db.execute("INSERT INTO audit(detail) VALUES ('sent')")
    if case == "rename":
        db.execute("UPDATE jobs SET label = 'shipped'")
    db.commit()
    if case == "readonly":
        db.execute("PRAGMA query_only = ON")


def capture(db, case):
    state = {
        "source": sha256(SCHEMA).hexdigest(),
        "harness": sha256(Path(__file__).read_bytes()).hexdigest(),
        "sqlite": db.execute("SELECT sqlite_source_id()").fetchone()[0],
        "schema": db.execute("SELECT name,sql FROM sqlite_master ORDER BY name").fetchall(),
        "jobs": db.execute(READ).fetchall(),
        "max_id": db.execute("SELECT max(id) FROM jobs").fetchone()[0],
        "query_only": db.execute("PRAGMA query_only").fetchone()[0],
        "audit": db.execute("SELECT * FROM audit ORDER BY id").fetchall(),
    }
    if case != "missing":  # Simulated incomplete capture. The DB still has a sequence.
        state["sequence"] = db.execute(
            "SELECT seq FROM sqlite_sequence WHERE name='jobs'"
        ).fetchone()[0]
    return state


def compare(previous, current, fields):
    absent = [key for key in fields if key not in previous or key not in current]
    changed = [key for key in fields if key not in absent and previous[key] != current[key]]
    return {"action": "rerun" if absent or changed else "cite history",
            "missing": absent, "changed": changed}


def observe(db):
    rows = db.execute(READ).fetchall()
    display = {"result": "pass" if rows == [(1, "packed")] else "fail", "rows": rows}
    try:
        new_id = db.execute(INSERT).lastrowid
        db.commit()
        enqueue = {"id": new_id, "result": "pass"}
        try:
            new_id.to_bytes(1, "big")
        except OverflowError:
            enqueue["result"] = "fail"
    except sqlite3.OperationalError as error:
        enqueue = {"result": "error", "detail": str(error)}
    return {"display": display, "enqueue": enqueue}


def run():
    # Expected actions and outcomes were specified independently of the comparison.
    # Each pair uses display first, enqueue second.
    expected = {
        "base":     ("cc", "pass", "pass", 255),
        "advanced": ("cr", "pass", "fail", 256),
        "audit":    ("cc", "pass", "pass", 255),
        "rename":   ("rc", "fail", "pass", 255),
        "readonly": ("cr", "pass", "error", None),
        "missing":  ("cr", "pass", "fail", 256),
    }
    records = {}
    for case, (actions, display, enqueue, new_id) in expected.items():
        with closing(sqlite3.connect(":memory:")) as db:
            prepare(db, case)
            state = capture(db, case)
            base = state if case == "base" else records["base"]["state"]
            decisions = {name: compare(base, state, fields) for name, fields in REQUIRES.items()}
            # Two deliberately inadequate alternatives.
            by_rows = compare(base, state, COMMON + ("jobs",))
            by_rows_seq = compare(base, state, COMMON + ("jobs", "sequence"))
            observed = observe(db)
            assert "".join(decisions[k]["action"][0] for k in REQUIRES) == actions, case
            assert observed["display"]["result"] == display, case
            assert observed["enqueue"]["result"] == enqueue, case
            assert observed["enqueue"].get("id") == new_id, case
            for name, decision in decisions.items():
                if case != "base" and decision["action"] == "cite history":
                    assert records["base"]["observed"][name] == observed[name], case
            records[case] = dict(state=state, decisions=decisions, observed=observed,
                                 by_rows=by_rows, by_rows_seq=by_rows_seq)
    assert records["advanced"]["by_rows"]["action"] == "cite history"
    assert records["readonly"]["by_rows_seq"]["action"] == "cite history"
    assert records["audit"]["state"]["audit"] != base["audit"]
    assert records["missing"]["decisions"]["enqueue"]["missing"] == ["sequence"]
    # Falsification outside the stable-state model. Capture matches, then a job
    # arrives and disappears between capture and execution.
    with closing(sqlite3.connect(":memory:")) as db:
        prepare(db, "base")
        before = capture(db, "base")
        decision = compare(base, before, REQUIRES["enqueue"])
        db.execute(INSERT)
        db.execute("DELETE FROM jobs WHERE label = 'queued'")
        db.commit()
        after = capture(db, "base")
        observed = observe(db)
        assert decision["action"] == "cite history"
        assert before["jobs"] == after["jobs"]
        assert observed["enqueue"] == {"id": 256, "result": "fail"}
        records["stale_capture"] = dict(before=before, after=after,
                                        enqueue_decision=decision, observed=observed)
    return records


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
