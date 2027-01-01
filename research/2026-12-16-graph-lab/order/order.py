"""Synthetic SQLite migration paths. Python 3.9+, no network or Vepo runtime required."""
import argparse
from contextlib import closing
import hashlib
import itertools
import json
from pathlib import Path
import sqlite3
import tempfile

SCHEMA = """
CREATE TABLE member(id INTEGER PRIMARY KEY, plan TEXT, cents INTEGER, note TEXT);
CREATE TABLE archive(member_id INTEGER PRIMARY KEY, note TEXT);
CREATE TABLE inbox(item TEXT);
CREATE TABLE delivered(item TEXT);
CREATE TABLE labels(name TEXT);
CREATE TABLE ran(name TEXT PRIMARY KEY);
INSERT INTO inbox VALUES ('welcome');
"""
SEED = [(1, 'legacy', 100, 'original'), (2, 'pro', 300, 'retain')]
REPRICE = ["UPDATE member SET cents=125 WHERE plan='legacy'",
           "UPDATE member SET plan='basic' WHERE plan='legacy'"]
CASES = {
    "reprice": REPRICE,
    "archive": ["INSERT INTO archive SELECT id,note FROM member WHERE id=1",
                "UPDATE member SET note=NULL WHERE id=1"],
    "retire_inbox": ["INSERT INTO delivered SELECT item FROM inbox", "DROP TABLE inbox"],
    "separate_rows": ["UPDATE member SET cents=125 WHERE id=1",
                      "UPDATE member SET cents=325 WHERE id=2"],
    "additive": ["UPDATE member SET cents=cents+20", "UPDATE member SET cents=cents+5"],
    "unordered_labels": ["INSERT INTO labels VALUES ('red')", "INSERT INTO labels VALUES ('blue')"],
    "no_legacy": REPRICE,
    "three_way": ["UPDATE member SET plan='basic' WHERE id=1",
                  "UPDATE member SET note='approved' WHERE id=1",
                  "UPDATE member SET cents=80 WHERE plan='basic' AND note='approved'"],
}
# Domain projection for this fixture. The app treats labels as an unordered bag.
READS = {
    "members": "SELECT id, plan, cents, note FROM member ORDER BY id",
    "archive": "SELECT member_id, note FROM archive ORDER BY member_id",
    "delivered": "SELECT item FROM delivered ORDER BY item",
    "labels": "SELECT name FROM labels ORDER BY name",
}

def migration_files(scripts):
    return {chr(65+i): sql for i, sql in enumerate(scripts)}

def replay(scripts, seed, prefix):
    # Persist data across steps of one path. Start a new DB for each other path.
    with tempfile.TemporaryDirectory() as scratch:
        root = Path(scratch)
        db = root / 'state.sqlite'
        with closing(sqlite3.connect(db)) as con, con:
            con.executescript(SCHEMA)
            con.executemany("INSERT INTO member VALUES (?,?,?,?)", seed)
        # Each step gets an immutable SQL snapshot. The final snapshot has the
        # identical manifest even when the orders in the ledger differ.
        history, logs, failure = [], [], None
        for i, visible in enumerate([prefix[:n] for n in range(1, len(prefix)+1)] + [sorted(scripts)]):
            source = root / str(i)
            source.mkdir()
            for key in visible:
                (source / (key + ".sql")).write_text(scripts[key], encoding='utf-8')
            files = sorted(source.glob("*.sql"))
            digest = hashlib.sha256()
            for f in files:
                digest.update(f.name.encode() + b'\0' + f.read_bytes() + b'\0')
            history.append({"visible": "".join(f.stem for f in files), "source_sha256": digest.hexdigest()})
            with closing(sqlite3.connect(db)) as con:
                for f in files:
                    if con.execute("SELECT 1 FROM ran WHERE name=?", (f.name,)).fetchone():
                        continue
                    try:
                        with con:
                            cur = con.execute(f.read_text(encoding='utf-8'))
                            con.execute("INSERT INTO ran VALUES (?)", (f.name,))
                        logs.append({"migration": f.stem, "rows": cur.rowcount})
                    except sqlite3.Error as exc:
                        failure = {"migration": f.stem, "message": str(exc)}
                        break
            if failure:
                break
        with closing(sqlite3.connect(db)) as con:
            assert con.execute('PRAGMA integrity_check').fetchone()[0] == "ok"
            view = {k: [list(row) for row in con.execute(sql)] for k, sql in READS.items()}
            raw_labels = [r[0] for r in con.execute("SELECT name FROM labels ORDER BY rowid")]
            applied = [r[0] for r in con.execute("SELECT name FROM ran ORDER BY name")]
            if not failure:
                assert applied == sorted(key + ".sql" for key in scripts)
        return dict(path="direct" if not prefix else ">".join(prefix) + ">joined",
                    snapshots=history, applied=logs, error=failure, business=view,
                    labels_in_insert_order=raw_labels)

def compare(scripts, seed):
    # A direct installation, plus all permutations loaded one sibling at a time.
    prefixes = [()] + [p[:-1] for p in itertools.permutations(scripts)]
    runs = [replay(scripts, seed, p) for p in prefixes]
    assert len({r["snapshots"][-1]["source_sha256"] for r in runs}) == 1
    for run in runs:
        if run["error"]:
            run["changed_tables"] = None
        else:
            run["changed_tables"] = [k for k in READS
                                     if run["business"][k] != runs[0]["business"][k]]
    outcome = ("execution_error" if any(r["error"] for r in runs)
               else "business_difference" if any(r["changed_tables"] for r in runs)
               else "equivalent_for_projection")
    return dict(status=outcome, scripts=scripts, seed=seed, runs=runs)

def study():
    cases = {k: compare(migration_files(s), SEED[1:] if k == 'no_legacy' else SEED)
             for k, s in CASES.items()}
    costs = lambda name: [r["business"]["members"][0][2] for r in cases[name]["runs"]]
    assert costs("reprice") == [125, 125, 100]
    assert [r["business"]["archive"][0][1] for r in cases["archive"]["runs"]] == [
        'original', 'original', None]
    assert all(r["business"]["members"][0][3] is None for r in cases["archive"]["runs"])
    assert cases["retire_inbox"]["runs"][2]["error"]["migration"] == "A"
    assert [r["error"] is None for r in cases["retire_inbox"]["runs"]] == [True, True, False]
    for k in ('separate_rows', 'additive', 'unordered_labels', 'no_legacy'):
        assert cases[k]["status"] == "equivalent_for_projection"
    assert cases["unordered_labels"]["runs"][1]["labels_in_insert_order"] != cases["unordered_labels"]["runs"][2]["labels_in_insert_order"]
    triple = cases["three_way"]
    pairs = {a+b: compare({k: triple["scripts"][k] for k in (a,b)}, SEED)
             for a,b in itertools.combinations("ABC",2)}
    assert all(t["status"] == "equivalent_for_projection" for t in pairs.values())
    assert costs('three_way')[0] == 80 and sorted(costs('three_way')[1:]) == [80,80,100,100,100,100]
    # Swap B and C after A. This witness cannot be obtained by checking B/C
    # on the unmodified seed alone.
    divergent = [r for r in triple['runs'][1:] if r['changed_tables']]
    return dict(sqlite=sqlite3.sqlite_version, schema=SCHEMA, projection=READS, cases=cases,
                pair_checks=pairs, databases=sum(len(c["runs"]) for c in [*cases.values(),*pairs.values()]),
                counterexample={"equal_pairs":sorted(pairs), "direct_cents":80,
                                "divergent_orders": ["".join(m["migration"] for m in r['applied']) for r in divergent],
                                "divergent_cents":100})

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', required=True, type=Path)
    args = parser.parse_args()
    result = study()
    with args.out.open('x', encoding='utf-8') as out:
        json.dump(result, out, indent=2)
        out.write('\n')
    print(json.dumps({"databases":result["databases"],"cases":{k:v["status"] for k,v in result["cases"].items()},
                      "counterexample":result["counterexample"]}))
