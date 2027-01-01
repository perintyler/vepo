"""Compute one panel on incomparable projections of a disposable Vepo merge."""
from contextlib import closing
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import tempfile

from fixture import fixture
from panel_count_control import pre, read, execute
from walk_choice_control import report
from range_order_control import answer


def run(where,build=False):
    with tempfile.TemporaryDirectory(prefix="panel-native-") as folder:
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
    empty=[e for e in hi if e[0]!=z]
    pop=[hi,lo,hidden,empty,hi[::-1]]
    src=pre+f"#eval IO.println (panelText {ids} {pop})\n"
    for g in pop:
        src+=f"example : some (observe {g} {ids}) = {report(g,ids)} := by decide +kernel\n"
    print("ranks",ranks,"edges",hi,"commands",src)
    out=execute(where,src)
    assert len(out)==1
    n,keys=read(out[0])
    mixed=[answer(g,ids) for g in pop]
    assert mixed==[(2,base),(3,base),(2,base),None,(2,base)]
    assert n==2 and keys[0]==keys[2]==keys[4]
    assert len(set(map(tuple,keys)))==3
    assert all((mixed[i]==mixed[j])==(keys[i]==keys[j]) for i in range(5) for j in range(5))
    print(mixed,keys,n,"tests for five projections in three classes")
