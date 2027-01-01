"""Independent finite tables, SQL sanity and replay checks. No candidate builds."""
import json
from pathlib import Path
import sqlite3
import subprocess
import sys

if not __debug__:
    raise SystemExit("Assertions required. Run without -O.")
D = Path(__file__).resolve().parent


def verify(name):
    data = subprocess.check_output([sys.executable,"-B",str(D/(name+".py"))])
    assert data == (D/(name+".json")).read_bytes(), name+" drift"
    return json.loads(data)


def toy():
    r = verify("decision")
    assert len(r["arrows"]) == 1 and r["swapped"]["arrows"] == r["arrows"]
    assert [a[-1] for a in r["attempts"]] == ["A@1","B@1"]
    assert [a[-1] for a in r["swapped"]["attempts"]] == ["B@1","A@1"]
    assert [a[:-1] for a in r["swapped"]["attempts"]] == [a[:-1] for a in r["attempts"]]
    assert r["approval_cited"] == ["ADR@1","old"]
    assert r["line_map_remaining"] == ["A@1"]
    assert r["unexplained"] == ["withCopy@1/preview"]
    t = r["valid/known"]
    assert t["6/6"]["note"] == ["note@1"] and t["6/12"]["note"] == ["note@2"]
    assert t["6/6"]["expected"] == t["8/8"]["expected"] == [[0],[0],[1],[1],[1]]
    assert t["8/9"]["expected"] == [[0],[0],[1],[1,2],[1,3]]
    assert r["minimal_conflicts"] == [["ADR@2","B@1"]]
    assert set(r["conflict"].values()) == {"policy conflict"}
    assert set(r["before"].values()) == set(r["other_env"].values()) == {"unknown"}
    assert r["contradictory_retry"] == "inconsistent observations"
    assert all(v["action"]=="ask owner" for v in r["copy"].values())
    assert r["copy"]["5"]["families"] == ["text"]
    assert r["copy"]["12"]["claims"] == ["h","u"]
    assert r["binding_with_dispute"]["action"] == "ask owner"
    assert r["binding_resolved"]["action"] == "evaluate"
    assert r["domain"] == [-1,0,1,2,3]
    desired = [0,0,1,2,3]
    assert t["10/12"]["expected"] == [[x] for x in desired]
    # Independent baseline. Compare a five-example review form with output
    # tables by literal equality, without using the claims or implementation.
    tables = {"cap":[-1,0,1,1,1],"raw":[-1,0,1,2,3],"clamp":[0,0,1,1,1],
              "floor":desired,"special3":[0,0,1,2,1],"rewrite":desired,"special4":desired}
    assert r["probes"] == tables
    assert r["factors"]["floor"] == {"expression":"max(0, x)","removed":1}
    assert [n for n in r["factors"] if tables[n] == desired] == ["floor"]
    assert r["after"] == {k:"passes bounded contract" if v==desired else "reject"
                          for k,v in tables.items()}
    # Necessary columns proved by pairs differing in exactly one position.
    for key,a,b,x in [("expanded_cover","raw","floor",-1),
                      ("expanded_cover","clamp","special3",2),
                      ("expanded_cover","floor","special3",3)]:
        assert [i for i,u,v in zip(r["domain"],tables[a],tables[b]) if u!=v] == [x]
        assert x in r[key]["questions"]
    assert r["core_cover"]["questions"] == [-1,2]
    assert r["expanded_cover"]["questions"] == [-1,2,3]
    assert r["against_floor"]["questions"] == [-1,3]
    assert r["expanded_plus4"]["unresolved"] == [["floor","rewrite"]]
    assert r["mutant_agrees_on_questions"] and r["mutant_fails_at"] == [1]
    dl = sqlite3.connect(":memory:")
    dl.executescript((D/"history.sql").read_text())
    assert dl.execute("PRAGMA foreign_key_check").fetchall() == []
    assert dl.execute("SELECT COUNT(*) FROM port WHERE eid='eM' AND state='clamped'").fetchone() == (2,)
    print("PASS synthetic review, independent answer table, controls and SQL references")


def frozen():
    r = verify("frozen")
    assert sum(v["same_blob"] for v in r["first_vs_moved"].values()) == 1
    assert sum(v["same_edit_lines"] for v in r["first_vs_moved"].values()) == 3
    assert len({r[t]["test_blob"] for t in ("first","rest","moved")}) == 1
    assert [len(r[t]["preserve_probe_lines"]) for t in ("first","rest","moved")] == [2,3,2]
    print("PASS frozen hashes, probe counts and transfer comparison")


if __name__ == "__main__":
    toy()
    if "--toy-only" not in sys.argv:
        frozen()
