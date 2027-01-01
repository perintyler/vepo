"""Check the shared base of two disposable Vepo children and projected alternatives."""
from contextlib import closing
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import tempfile

from fixture import fixture
from forkbit_controls import execute
from forkbit_single_control import bridge
from range_order_control import answer


def run(where,build=False):
    with tempfile.TemporaryDirectory(prefix="forkbit-native-") as folder:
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
    fork=sorted([e for e in hi if e[0] in (a,b)])
    assert fork==sorted([(a,base),(b,base)])
    rename={a:0,b:1,base:2}
    abstract=sorted((rename[i],rename[j]) for i,j in fork)
    assert abstract==[(0,2),(1,2)]
    cases=[(hi,[a,b],(2,base)),(fork,[a,b],(2,base)),([],[a,b],None),
           (abstract,[0,1],(2,2)),([],[0,1],None)]
    for p in [[],abstract,[(0,3),(1,3)]]:
        cases.append((p+bridge(4),[4,10],(5,p[0][1]) if p else (6,0)))
    src=""
    for g,w,winner in cases:
        assert answer(g,w)==winner
        result="none" if winner is None else f"some ({winner[1]},{winner[0]})"
        src+=f"example : choose (book {g} {w}) {w} = {result} := by decide +kernel\n"
        for target in set([0,base,2,3]):
            bit=str(bool(winner and winner[1]==target)).lower()
            src+=f"example : Panel.bit {g} ⟨{w},{target},10⟩ = {bit} := by decide +kernel\n"
    print("native order",ranks,"visible",a,b,"shared",base,"renaming",rename)
    print(src)
    assert execute(where,src)==[]
    print(len(cases),"direct answers checked with their target bits, only the first graph is native")
