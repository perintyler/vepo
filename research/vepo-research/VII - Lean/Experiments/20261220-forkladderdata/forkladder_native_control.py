"""Read actual parents and validate the generated extension and both price cases."""
from contextlib import closing
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import tempfile

from fixture import fixture
from forktoll_maxima_control import chain
from forkladder_shape_control import batch,member


def run(where,build=False):
    with tempfile.TemporaryDirectory(prefix="forkladder-native-") as folder:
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
    alt=model+chain(a+1,6,7,4)
    cases=[([a,b],hi,5,base,4),([b,c],hi,5,base,4)]
    cases.extend((ids,g,11,i,h) for g,h in [(model,5),(alt,5),(alt,4)])
    out=batch(where,cases)
    assert [v[0] for v in out]==[True,False,True,False,True]
    assert [member(xs,g,x) for xs,g,_,x,_ in cases]==[True,False,True,False,False]
    assert out[2][3][2]==out[3][3][2] and out[3][3][1]==(15,6)
    print("2 acquired cases, 3 modeled cases including undercounted hidden ranks")
