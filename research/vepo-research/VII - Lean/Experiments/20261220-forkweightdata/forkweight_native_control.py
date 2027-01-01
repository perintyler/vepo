"""Use the acquired order and a modeled third port to check both budgets."""
from contextlib import closing
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import tempfile

from fixture import fixture
from forkweight_tips_control import packet
from forkexit_family_control import observe
from forkdual_root_control import member


def run(where,build=False):
    with tempfile.TemporaryDirectory(prefix="forkweight-native-") as folder:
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
    for xs in [[a,b],[b,c]]:
        ext,w,n=packet(where,xs,base,3)
        _,r,s=observe(ext+hi,w)
        assert (r[1]==s[1]==base)==member(xs,hi,base)
        print("acquired",xs,n,len(w))
    i=base+1
    xs=[a+1,b+1,6]
    g=[(x+1,y+1) for x,y in hi]+[(6,i)]
    ext,w,n=packet(where,xs,i,6)
    assert len(w)==15 and n==15-sum(x<i for x in xs)
    new=[a for x,a in zip(xs,w[:3],strict=True) if x>i]+w[3:]
    assert len(new)==n and set(new)==set(w)
    for history in [g,g+[(a+1,0),(0,7),(7,8),(8,6)]]:
        for raw in [w,new]:
            mx,r,s=observe(ext+history,raw)
            assert mx==w[-3:] and (r[1]==s[1]==i)==member(xs,history,i)
    print("modeled",xs,"target",i,"uniform",len(w),"lower",n)
