"""Compare schedules with endpoint budgets on five acquired ranks."""
from contextlib import closing
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import tempfile

from fixture import fixture
from forklimited_controls import execute
from ast import literal_eval
from forklimited_plan_control import plan
from forklimited_upper_control import agrees
from forkcap_dag_control import acyclic
from range_order_control import answer


def run(where,build=False):
    with tempfile.TemporaryDirectory(prefix="forklimited-native-") as folder:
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
    ids=[a,b]
    assert answer(hi,ids)==(2,base)
    fork=[(a,base),(b,base)]
    cases=[(hi,3),(fork,1),(fork+[(a,c),(c,b)],2),(fork+[(b,z),(z,a)],2),
           (fork+[(a,c),(c,z),(z,b)],3)]
    src="""def inspectSet (ids : Word) (i h : Nat) (es : Edges) : IO Unit := do
  let ws := schedule ids i h 4
  IO.println ws
  IO.println (ws.all fun w => outcome es w == some (i,w.length))
#eval do
"""
    for es,h in cases:
        src+=f"  inspectSet {ids} {base} {h} {es}\n"
    print("full order",ranks,"edges",hi,"ports",ids,"base",base)
    print(src)
    out=execute(where,src)
    for j,((es,h),result,label) in enumerate(zip(cases,out[::2],out[1::2],strict=True)):
        assert acyclic(es) and len({x for e in es for x in e}-set(ids))==h
        tests=literal_eval(result)
        assert sorted(tests)==sorted(plan(ids,base,h,4))
        assert all(agrees(es,w,base) for w in tests)==(j<2)
        assert label==str(j<2).lower()
        print("budget",h,result,label)
    print("five parent cases, three artificial paths detected")
