"""Test a score-only difference on a disposable Vepo merge projection."""
from contextlib import closing
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import tempfile

from fixture import fixture
from suite_inspect_control import emit, pre, read, execute, answer
from relay_price_control import cloned


def run(where,build=False):
    with tempfile.TemporaryDirectory(prefix="range-native-") as folder:
        root=Path(folder)
        fixture(root)
        env={k:v for k,v in os.environ.items() if not k.startswith(("GIT_","VEPO_"))}
        def resolve(ref):
            r=json.loads(subprocess.check_output(["vepo","read",ref,"marker","--json"],
                          cwd=root,env=env,text=True,timeout=30))
            return r["delta_id"]
        names=list(map(resolve,["base","aa","bb","cc","bc"]))
        ranks=sorted(names)
        assert len(set(names))==5
        ix={v:i for i,v in enumerate(ranks)}
        base,a,b,c,z=map(ix.get,names)
        with closing(sqlite3.connect((root/".vepo/vepo.db").as_uri()+"?mode=ro",uri=True)) as db:
            db.execute("BEGIN")
            hi=sorted((ix[node],ix[p]) for node in ranks for p, in db.execute(
                      "select parent_id from delta_parents where delta_id=?",(node,)))
        assert hi==sorted([(c,a),(a,base),(b,base),(z,b),(z,c)])
    lo=[e for e in hi if e!=(z,b)]
    hidden=[e for e in hi if e!=(z,c)]
    ids=[base,z]
    code=pre+emit(lo,hi,ids)+emit(hidden,hi,ids)
    print(ranks,code,sep="\n")
    loss,keep=execute(where,code)
    assert keep=="equal"
    w,candidate,n=read(loss,lo,hi)
    assert set(w)==set(ids) and candidate==base
    assert answer(lo,w)==(n+w.count(z),base)
    print("preserved ID",candidate,"totals",n,n+w.count(z),"word",w)
    # Build fresh local queries on two ports and map those ports to extracted ranks.
    ports=[ids.index(x) for x in w]
    s=2*n+1+2*len(w)
    p,tips=cloned(5,s,ports*2)
    edges=[(x,ids[y] if y<5 else y) for x,ys in p.items() for y in ys]
    assert answer(hi+edges,tips)==(6*len(w)+2*n,base)
    assert answer(lo+edges,tips)==(6*len(w)+2*n+1,5+s)
    print("projected strict queries",tips,answer(hi+edges,tips),answer(lo+edges,tips))
