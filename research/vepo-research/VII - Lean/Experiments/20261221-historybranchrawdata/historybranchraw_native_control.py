"""Project a disposable graph's rank order onto the two-site extension."""
from contextlib import closing
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import tempfile

from fixture import fixture


def project():
    with tempfile.TemporaryDirectory(prefix="historybranchraw-native-") as folder:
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
    hub,sink=sorted([b,z])
    leaves=[base,a,c]
    order=[hub,sink,*leaves,5,6]
    base_edges=[(hub,sink)]+[(x,hub) for x in leaves]+[(5,hub),(6,5),(6,sink)]
    graphs=[base_edges+[(i,sink) for j,i in enumerate(leaves) if not s>>j&1]
            for s in range(8)]
    return order,graphs


def run(where,build=False):
    from itertools import product
    from historybranchraw_charge_control import test,view,partition
    order,graphs=project()
    flip=0
    for w in product(range(7),repeat=4):
        ws=[order.index(x) for x in w]
        obs=[view(g,w)[1] for g in graphs]
        flags=[test(3,s,ws) for s in range(8)]
        assert partition(obs)==partition(flags)
        flip+=partition(obs)!=partition(test(3,s,list(dict.fromkeys(ws))) for s in range(8))
    assert flip
    print("2401 projected raw partitions,",flip,"affected by duplicate removal")
