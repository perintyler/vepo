"""Untimed, isolated transaction specification. Never opens Vepo or a user database."""
import hashlib
import itertools
import json
import multiprocessing as mp
import os
import sqlite3
import sys
import tempfile
from pathlib import Path


def digest(data):
    return hashlib.sha256(data).hexdigest()


def connect(path):
    db = sqlite3.connect(path, isolation_level=None, timeout=0)
    db.execute("PRAGMA foreign_keys=ON")
    db.execute("PRAGMA synchronous=FULL")
    assert db.execute("PRAGMA synchronous").fetchone() == (2,)
    return db


def install(db, data):
    key = digest(data)
    db.execute("INSERT OR IGNORE INTO buffers VALUES (?,?)", (key, data))
    if load(db, key) != data:
        raise ValueError("invalid existing content")
    return key


def load(db, key):
    row = db.execute("SELECT payload FROM buffers WHERE key=?", (key,)).fetchone()
    if not row or digest(row[0]) != key:
        raise ValueError("missing or corrupt content")
    return row[0]


def head(db, name):
    return db.execute("SELECT epoch,seq,key FROM heads WHERE name=?", (name,)).fetchone()


def init(path=":memory:"):
    db = connect(path)
    if path != ":memory:":
        assert db.execute("PRAGMA journal_mode=WAL").fetchone() == ("wal",)
    db.executescript("""
    CREATE TABLE buffers(key TEXT PRIMARY KEY,payload BLOB NOT NULL);
    CREATE TABLE heads(name TEXT PRIMARY KEY,epoch INT,seq INT,key TEXT REFERENCES buffers);
    CREATE TABLE pins(id TEXT PRIMARY KEY,key TEXT REFERENCES buffers);
    CREATE TABLE receipts(id TEXT PRIMARY KEY,request TEXT,epoch INT,seq INT,key TEXT REFERENCES buffers);
    """)
    db.execute("INSERT INTO heads VALUES ('draft',1,0,?)", (install(db, b"draft"),))
    db.execute("INSERT INTO heads VALUES ('ref',1,0,?)", (install(db, b"base"),))
    db.execute("INSERT INTO pins SELECT 'freeze',key FROM heads WHERE name='draft'")
    return db


class Refused(Exception):
    pass


def apply(db, rid, name, expected, payload=None, frozen=None, fault=None):
    """One writer. A frozen draft token is required for promotion into ref."""
    def stop(point):
        if fault == point:
            os._exit(71)  # Disposable worker only. No exception unwinding or close.

    request = digest(json.dumps([name, expected, None if payload is None else digest(payload),
                                 frozen]).encode())
    db.execute("BEGIN IMMEDIATE")
    try:
        done = db.execute("SELECT request,epoch,seq,key FROM receipts WHERE id=?", (rid,)).fetchone()
        if done:
            if request != done[0]:
                raise Refused("request id reused")
            load(db, done[3])
            db.commit()
            return done[1:]
        if head(db, name) != expected:
            raise Refused("head moved")
        if frozen is not None:
            pinned = db.execute("SELECT key FROM pins WHERE id='freeze'").fetchone()
            if name != "ref" or head(db, "draft") != frozen or pinned != (frozen[2],):
                raise Refused("stale or unpinned draft")
            # Stand-in encoding with a distinct namespace, no real Delta or external CAS.
            payload = b"encoded:" + load(db, frozen[2])
        stop("validated")
        new = (expected[0], expected[1] + 1, install(db, payload))
        stop("objects")
        db.execute("UPDATE heads SET seq=?,key=? WHERE name=?", (new[1], new[2], name))
        stop("head")
        db.execute("INSERT INTO receipts VALUES (?,?,?,?,?)", (rid, request, *new))
        stop("receipt")
        db.commit()
        stop("committed")
        return new
    except BaseException:
        db.rollback()
        raise


def collect(db):
    db.execute("BEGIN IMMEDIATE")
    try:
        for (key,) in db.execute("SELECT key FROM heads UNION SELECT key FROM pins "
                                 "UNION SELECT key FROM receipts"):
            load(db, key)
        db.execute("DELETE FROM buffers WHERE key NOT IN "
                   "(SELECT key FROM heads UNION SELECT key FROM pins UNION SELECT key FROM receipts)")
        db.commit()
    except BaseException:
        db.rollback()
        raise


def rejected(operation, kind=Refused):
    try:
        operation()
    except kind:
        return
    raise AssertionError("unexpected acceptance")


def worker(path, args, fault):
    apply(connect(path), *args, fault=fault)


def test_crash():
    for action, point in itertools.product(("edit", "promote"),
                                           ("validated", "objects", "head", "receipt", "committed")):
        with tempfile.TemporaryDirectory(prefix="draft-test-") as tmp:
            path = Path(tmp) / "test.sqlite"
            db = init(path)
            name = "draft" if action == "edit" else "ref"
            old = head(db, name)
            new_bytes = b"edited" if action == "edit" else b"encoded:draft"
            new = (1, 1, digest(new_bytes))
            args = ("rpc1", name, old, b"edited") if action == "edit" else (
                "rpc1", name, old, None, head(db, "draft"))
            db.close()
            p = mp.get_context("spawn").Process(target=worker, args=(path, args, point))
            p.start()
            p.join()
            assert p.exitcode == 71
            db = connect(path)
            assert db.execute("PRAGMA integrity_check").fetchall() == [("ok",)]
            assert db.execute("PRAGMA foreign_key_check").fetchall() == []
            committed = point == "committed"
            assert head(db, name) == (new if committed else old)
            assert db.execute("SELECT count(*) FROM receipts").fetchone() == (int(committed),)
            assert db.execute("SELECT count(*) FROM buffers").fetchone() == (2 + int(committed),)
            collect(db)
            assert apply(db, *args) == new
            moved = apply(db, "rpc2", name, new, b"later")
            collect(db)
            assert apply(db, *args) == new and head(db, name) == moved
            assert load(db, new[2]) == new_bytes
            rejected(lambda: apply(db, "rpc1", name, moved, b"different"))
            db.close()
            print("PASS worker exit", action, point, "=>", "new" if committed else "old",
                  "then retry and delayed retry")


def test_schedules():
    # Independent flat-byte oracle. Every edit starts from the same observed state.
    for order in itertools.permutations("ABXPG"):
        db = init()
        d, h = head(db, "draft"), head(db, "ref")
        jobs = {"A": ("draft", d, b"A"), "B": ("draft", d, b"B"),
                "X": ("ref", h, b"external"), "P": ("ref", h, None, d)}
        draft, ref = b"draft", b"base"
        for event in order:
            if event == "G":
                collect(db)
            else:
                accept = ((event in "AB" and draft == b"draft") or
                          (event == "X" and ref == b"base") or
                          (event == "P" and draft == b"draft" and ref == b"base"))
                try:
                    apply(db, event, *jobs[event])
                except Refused:
                    assert not accept
                else:
                    assert accept
                    if event in "AB":
                        draft = event.encode()
                    else:
                        ref = b"external" if event == "X" else b"encoded:draft"
            assert load(db, head(db, "draft")[2]) == draft
            assert load(db, head(db, "ref")[2]) == ref
            assert load(db, d[2]) == b"draft"
        db.close()
    print("PASS 120 serialized orders of two agents, ref writer, promotion and GC")


def test_aba():
    for name, operation in itertools.product(("ref", "draft"), ("undo", "recreate")):
        db = init()
        d, h, old = head(db, "draft"), head(db, "ref"), head(db, name)
        if operation == "undo":
            mid = apply(db, "change", name, old, b"different")
            apply(db, "restore", name, mid, load(db, old[2]))
        else:
            db.execute("DELETE FROM heads WHERE name=?", (name,))
            db.execute("INSERT INTO heads VALUES (?,2,0,?)", (name, old[2]))
        now = head(db, name)
        assert now[2] == old[2] and now != old  # Value-only comparison would pass.
        rejected(lambda: apply(db, "promote", "ref", h, None, d))
        db.close()
        print("PASS stale token refused despite identical current value", name, operation)


def test_pins():
    db = init()
    root = head(db, "draft")
    apply(db, "edit", "draft", root, b"later")
    collect(db)
    assert load(db, root[2]) == b"draft"
    db.execute("DELETE FROM pins")
    collect(db)
    rejected(lambda: load(db, root[2]), ValueError)
    db.close()
    print("PASS frozen source survives head movement and GC until final pin release")
    db = init()
    d, h = head(db, "draft"), head(db, "ref")
    orphan = install(db, b"orphan")
    db.execute("UPDATE buffers SET payload=? WHERE key=?", (b"broken", d[2]))
    rejected(lambda: apply(db, "bad", "ref", h, None, d), ValueError)
    assert head(db, "ref") == h
    rejected(lambda: collect(db), ValueError)
    assert load(db, orphan) == b"orphan"
    db.close()
    print("PASS corrupt reachable buffer blocks promotion and sweep")


def test_writer_lock():
    with tempfile.TemporaryDirectory(prefix="draft-lock-") as tmp:
        path = Path(tmp) / "test.sqlite"
        first, second = init(path), connect(path)
        first.execute("BEGIN IMMEDIATE")
        for attempt in (lambda: second.execute("BEGIN IMMEDIATE"), lambda: collect(second)):
            try:
                attempt()
            except sqlite3.OperationalError as error:
                assert error.sqlite_errorcode == sqlite3.SQLITE_BUSY
            else:
                raise AssertionError("concurrent writer admitted")
        first.rollback()
        collect(second)
        second.close()
        first.close()
    print("PASS second connection writer and GC excluded inside writer transaction")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O to enable assertions")
    print("Python", sys.version.split()[0], "SQLite", sqlite3.sqlite_version)
    test_schedules()
    test_aba()
    test_pins()
    test_writer_lock()
    test_crash()
    print("PASS isolated transaction model only")
