"""Insert a long crossing on one simulated branch of the acquired history."""
from contextlib import closing
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import tempfile

from fixture import fixture
from forktoll_maxima_control import observe,verify,chain
from forktoll_equal_control import ladder
from forkdual_root_control import member


def run(where,build=False):
    with tempfile.TemporaryDirectory(prefix="forktoll-native-") as folder:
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
    cases=[]
    for xs,g,t,x,m in [([a,b],hi,5,base,4),([b,c],hi,5,base,4),(ids,model,11,i,5)]:
        w,ext=ladder(xs,t,m)
        mx,f,r=observe(g+ext,w)
        assert (f[1]==r[1]==x)==member(xs,g,x)
        cases.append((g+ext,w))
        print(xs,"word",w,"maximal",mx,f,r)
    # 6 is above i in the order. Reserve 7 through 10 for four internal vertices.
    alt=model+ext+chain(a+1,6,7,4)
    cut,v,u=observe(alt,w)
    assert cut==mx and v==(2*len(w)-1,6) and r==u
    assert not member(ids,alt,i)
    cases.append((alt,w))
    verify(where,cases)
    print("2 acquired and 2 modeled records, new raw winner",v)
