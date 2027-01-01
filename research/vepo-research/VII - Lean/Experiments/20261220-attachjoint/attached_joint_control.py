"""Compare tagged keys, then check real parent collapse on a disposable Vepo graph."""
from itertools import product
from pathlib import Path
import os
import json
import subprocess
import tempfile


from attached_loss_control import bits
from fixture import fixture
from contextlib import closing
import sqlite3


def correspondence(root):
    fixture(root)
    env={k:v for k,v in os.environ.items() if not k.startswith(("GIT_","VEPO_"))}
    def read(ref,path="marker"):
        p=subprocess.run(["vepo","read",ref,path,"--json"],cwd=root,env=env,text=True,
                         capture_output=True,timeout=30)
        if p.returncode:
            return None
        return json.loads(p.stdout)["delta_id"]
    a,b,c,ac,bc=map(read,["aa","bb","cc","ac","bc"])
    assert all((a,b,c,ac,bc))
    with closing(sqlite3.connect((root/".vepo/vepo.db").as_uri()+"?mode=ro",uri=True)) as db:
        def parents(z):
            return sorted(i for i, in db.execute(
                "select parent_id from delta_parents where delta_id=?",(z,)))
        assert parents(c)==[a] and ac==c and parents(bc)==sorted([b,c])
        assert parents(a)==parents(b) and len(parents(a))==1
        assert [read(ac,"absent"),read(ac),read("unbound-ref")]==[None,c,None]
        base=parents(a)[0]
        print("ancestor collapse",a,c,ac,"incomparable merge",bc)
        print("ordered fixture verdicts",["read-refused",parents(bc)==sorted([b,c]),"lookup-refused"])
        assert len({a,b,c,bc,base})==5


def run(where,build=True):
    entries=[]
    for row in zip(*bits(3)):
        for tags in product(("ok","busy","absent"),repeat=len(row)):
            passed=frozenset(i for i,t in enumerate(tags) if t=="ok" and row[i])
            answers=tuple(("verdict",v) if t=="ok" else ("refused",t)
                          for v,t in zip(row,tags,strict=True))
            entries.append(((tags,passed),answers))
    assert all((a==b)==(x==y) for (a,x),(b,y) in product(entries,repeat=2))
    trace=[(0,False),(None,False),(0,True),(4,False)]
    resident=set()
    for i,hit in trace:
        if i is None:
            assert not hit
            continue
        (ts,passed),xs=entries[i]
        assert not hit or (ts,passed) in resident
        resident={(ts,passed)}
        assert xs==tuple(("verdict",int(j in passed)) if t=="ok" else ("refused",t)
                         for j,t in enumerate(ts))
    with tempfile.TemporaryDirectory(prefix="attached-repo-") as tmp:
        correspondence(Path(tmp))
    print(len(entries)**2,"comparisons, synthetic tags and cold trace, native collapse checked")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="attached-6-") as folder:
        run(Path(folder))
