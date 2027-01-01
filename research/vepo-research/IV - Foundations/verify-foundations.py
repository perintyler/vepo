"""Verify sealed sources, manifests and deterministic outputs. No historical code runs."""
import csv
import hashlib
import json
from pathlib import Path
import subprocess
import sys

here = Path(__file__).resolve().parent
ex = here / "Experiments"
root = here.parent
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def check_manifest(folder, rows):
    for row in rows:
        expected, name = row.split("  ",1)
        assert Path(name).name==name and sha(folder/name)==expected, (folder,name)
def replay(folder, program, answer, *args):
    out = subprocess.check_output([sys.executable,"-B",program,*args],cwd=folder)
    assert out==(folder/answer).read_bytes(), (folder,program)

if not __debug__:
    raise RuntimeError("Run without -O")
for i,kind in enumerate(["local","bits","range","observer","joint","shared","native"],1):
    d = ex / f"F{i:02}-{kind}"
    check_manifest(d,(d/"FREEZE").read_text().splitlines()[1:])
    check_manifest(d,(d/"EVIDENCE.sha256").read_text().splitlines())
    print("verified",d.name,sha(d/"REPORT.md"),flush=True)
    if i in (1,2,3,6):
        replay(d,"replay.py","results.txt")
    if i==1:
        replay(d,"challenge.py","challenge.txt")
    if i==4:
        historical = root / "Prior Research" / "vepo-study"
        replay(d,"replay.py","results.txt",historical)
        replay(d,"live_replay.py","policy.txt",historical)
        replay(d,"profiles.py","profiles.txt")
        replay(d,"stress.py","stress.txt")
    if i==5:
        replay(d,"joint.py","results.txt")
        replay(d,"probe.py","probe.txt")
        released = root / "Exchange" / "round-001"
        assert (d/"sources.json").read_bytes()==(released/"manifest.json").read_bytes()
        for role,info in json.loads((d/"sources.json").read_text()).items():
            assert sha(released/f"{role}.md")==info["sha256"]
    if i==7:
        for log in ("attempt1.log","fields.log","checked.log","final.log"):
            assert "table [[1, 0], [1, 1]] regrouped 0 1 flat 1" in (d/log).read_text()
        assert "including HEAD check 52" in (d/"final.log").read_text()
for number in [1,2]:
    seal=json.loads((here/"Outbox"/f"round-{number:03}.json").read_text())
    assert seal["round"]==number and seal["role"]=="foundations"
    assert sha(ex/seal["run"]/"REPORT.md")==seal["sha256"]
rows=list(csv.reader((here/"LEDGER.csv").open()))
assert all(len(r)==len(rows[0]) for r in rows)
for row in rows[1:]:
    assert (here/row[-1]).is_file()
print("Seven evidence sets, two local seals, four released sources, deterministic replays, native receipts and ledger links verified.")
print("For a fresh native fixture from the Slot use python3.13 -B",ex/"F07-native"/"final.py")
gate=ex/"G01-direct"
check_manifest(gate,(gate/"FREEZE").read_text().splitlines()[1:])
check_manifest(gate,(gate/"EVIDENCE.sha256").read_text().splitlines())
replay(gate,"count.py","counts.txt")
print("Workspace receipts and corrected top-level test counts verified.")
