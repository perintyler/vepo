"""Select one or two questions over all acquired edges."""
from contextlib import closing
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import tempfile

from fixture import fixture
from forkone_controls import execute
from forkone_rows_control import pre, call, check, member


def run(where,build=False):
    with tempfile.TemporaryDirectory(prefix="forkone-native-") as folder:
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
    print("full order",ranks,"edges",hi,"base",base)
    # Reserve 0 before all old ranks, and 6 after all old ranks.
    i=base+1
    ids=[a+1,b+1,6]
    model=[(x+1,y+1) for x,y in hi]+[(6,i)]
    rival=model+[(b+1,0),(6,0)]
    missing=[p for p in model if p!=(a+1,i)]
    crossing=model+[(a+1,b+1)]
    cases=[([a,b],hi,5,base,3,False),([b,c],hi,5,base,3,False)]
    cases.extend((ids,g,7,i,4,False) for g in [model,missing,rival,crossing])
    src=pre+"#eval do\n"+"".join(call(*p) for p in cases)
    print(src)
    lines=iter(execute(where,src))
    got=[check(lines,*p) for p in cases]
    assert not list(lines)
    assert got==[member(xs,g,x) for xs,g,_,x,_,_ in cases]==[True,False,True,False,False,False]
    print("6 one- or two-question classifications, acquired graph and modeled variations")
