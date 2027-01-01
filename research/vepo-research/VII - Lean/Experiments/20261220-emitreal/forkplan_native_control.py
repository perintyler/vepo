"""Rescore generated strategy packets using every acquired edge."""
from contextlib import closing
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import tempfile

from fixture import fixture
from forkplan_controls import execute
from forkplan_retry_control import inspect, pre, call
from ranked_depth_control import minimum
from range_order_control import answer


def run(where,build=False):
    with tempfile.TemporaryDirectory(prefix="forkplan-native-") as folder:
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
    worlds=[i for i in range(6) if i not in ids]
    assert answer(hi,ids)==(2,base)
    masks=[[],[True],[True,True],[False,True,True]]
    cases=[(ids,5,worlds,2,20,base,mask) for mask in masks]
    full=pre.replace("demo","nativeTrace").replace("inspectPlan ids b xs e t i mask",
        f"simulate (fun p => (WalkLayers.verify {hi} p).getD false) (program ids b xs e t) mask").replace(
        "(e t i :","(e t _i :")
    src=pre+full+"#eval do\n"
    for c in cases:
        src+=call(*c)+call(*c).replace("demo","nativeTrace")
    print("full order",ranks,"edges",hi,"ports",ids,"base",base,"models",worlds)
    print(src)
    out=execute(where,src)
    assert len(out)==2*len(cases)
    n=0
    for case,x,y in zip(cases,out[::2],out[1::2],strict=True):
        assert x==y
        n+=inspect(x,*case,extra=[hi])
        print(case[-1],x)
    print(n,"packets,",len(cases),"paired full-graph traces, worst allowed",minimum(ids,worlds)+2)
