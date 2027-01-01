"""Use saturated rank budgets on a disposable fixture and inject a source alias on repeated inputs."""
from contextlib import closing
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import tempfile

from fixture import fixture
from forkskew_inputs_control import batch
from forkexit_family_control import observe
from forkdual_root_control import member


def run(where,build=False):
    with tempfile.TemporaryDirectory(prefix="forkskew-native-") as folder:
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
    t=9
    alt=model+[(a+1,0),(0,7),(7,8),(8,6)]
    alias=model+[(t+5+5*6,6)]
    cases=[([a,b],hi,5,base,30),([b,c],hi,5,base,30)]
    cases.extend((ids,g,t,i,30) for g in [model,alias,alt])
    out=batch(where,cases)
    verdicts=[v[0] for v in out]
    assert verdicts==[True,False,True,True,False]
    assert verdicts==[member(xs,g,x) for xs,g,_,x,_ in cases]
    assert out[2]==out[3]
    assert len(out[2][2])==15-sum(x<i for x in ids) and len(set(out[2][2]))==6
    ok,ext,w,_=out[3]
    assert observe(alias+ext,w)[2][1]==6
    print("2 native port choices, 3 modeled variants, untrimmed alias changes reduced winner")
