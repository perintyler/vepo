"""Constructed, in-memory SQLite snapshots. Run with Python 3.10+."""
import json
import sqlite3
from collections.abc import Callable
from dataclasses import dataclass
from itertools import product

# Event id, timestamp, tenant. The later event has a lower id than event 4.
ROWS = ((1, 10, "a"), (2, 10, "a"), (3, 11, "a"), (4, 10, "a"), (5, 10, "b"))
LIMIT = 3
TODAY = (1, (2, 4, 3))
SECOND = (4, (3,))
PAGES = tuple(page for n in range(LIMIT + 1)
              for page in product([row[0] for row in ROWS], repeat=n))


def exact(actual, expected):
    return actual == expected


def unordered(actual, expected):
    return set(actual) == set(expected)


@dataclass(frozen=True)
class State:
    predicate: str
    order: str = "stamp, id"
    seed: tuple = ROWS
    matches: Callable[[tuple, tuple], bool] = exact
    tenant_column: bool = True


TIME = "stamp > :stamp"
PAIR = "(stamp, id) > (:stamp, :id)"
STATES = {
    "current": State(TIME),
    "shelved": State(PAIR),
    "old_fixture": State(TIME, seed=((1, 9, "a"), *ROWS[1:])),
    "old_matcher": State(PAIR, order="stamp, id DESC", matches=unordered),
    "pre_tenant": State(PAIR, tenant_column=False),
    "shortcut": State("stamp >= :stamp AND id > :id"),
}


def run(state, case, external=False):
    """One donor test body. Switch just its two helper bindings."""
    cursor_id, expected = case
    seed, matches = (ROWS, exact) if external else (state.seed, state.matches)
    record = {"raw": "unavailable", "qualified": "unknown"}
    db = sqlite3.connect(":memory:")
    try:
        columns = "id INTEGER PRIMARY KEY, stamp INTEGER"
        if state.tenant_column:
            columns += ", tenant TEXT"
        db.execute(f"CREATE TABLE events ({columns})")
        db.executemany("INSERT INTO events(id, stamp, tenant) VALUES (?, ?, ?)", seed)
        rows = tuple(db.execute("SELECT id, stamp, tenant FROM events ORDER BY id"))
        stamp, = db.execute("SELECT stamp FROM events WHERE id = ?", (cursor_id,)).fetchone()
        request = dict(tenant="a", stamp=stamp, id=cursor_id, limit=LIMIT)
        record.update(rows=rows, request=request, expected=expected)

        sql = ("SELECT id FROM events WHERE tenant = :tenant "
               f"AND ({state.predicate}) ORDER BY {state.order} LIMIT :limit")
        page = tuple(row[0] for row in db.execute(sql, request))
        raw = "pass" if matches(page, expected) else "fail"
        record.update(page=page, raw=raw)
        planned_stamp = next(t for event, t, _ in ROWS if event == cursor_id)
        planned = dict(tenant="a", stamp=planned_stamp, id=cursor_id, limit=LIMIT)
        if rows != ROWS or request != planned:
            record["reason"] = "fixture or request changed"
        elif page not in PAGES:
            record["reason"] = "outside checked response domain"
        else:
            extra = [p for p in PAGES if matches(p, expected) and not exact(p, expected)]
            lost = [p for p in PAGES if exact(p, expected) and not matches(p, expected)]
            if extra or lost:
                record.update(reason="assertion changed" if lost else "weaker assertion",
                              extra_accepted=extra, lost=lost)
            else:
                record["qualified"] = raw
    except sqlite3.Error as error:
        record.update(reason="incompatible SQL", error=str(error))
    finally:
        db.close()
    return record


def experiment():
    first = {name: run(state, TODAY) for name, state in STATES.items()}
    fixed = {name: run(state, TODAY, external=True) for name, state in STATES.items()}
    second = {name: run(STATES[name], SECOND, external=True)
              for name, result in fixed.items() if result["qualified"] == "pass"}
    return dict(pages_checked_per_matcher=len(PAGES), native=first, external=fixed,
                second_cursor_for_survivors=second)


def verify(data):
    first, fixed = data["native"], data["external"]
    assert len(PAGES) == 156
    assert first["current"]["page"] == (3,)
    assert first["current"]["qualified"] == "fail"
    assert first["shelved"]["qualified"] == "pass"
    for name in ("old_fixture", "old_matcher"):
        assert first[name]["raw"] == "pass" and first[name]["qualified"] == "unknown"
        assert fixed[name]["qualified"] == "fail"
    assert first["old_fixture"]["request"]["stamp"] == 9
    assert first["old_matcher"]["page"] in first["old_matcher"]["extra_accepted"]
    assert len(first["old_matcher"]["extra_accepted"]) == 5
    for results in (first, fixed):
        assert results["pre_tenant"]["qualified"] == "unknown"
        assert "tenant" in results["pre_tenant"]["error"]
    assert {name: result["qualified"] for name, result in
            data["second_cursor_for_survivors"].items()} == {"shelved": "pass", "shortcut": "fail"}


if __name__ == "__main__":
    data = experiment()
    verify(data)
    print(json.dumps(data, indent=2))
