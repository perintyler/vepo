"""Exercise a projected chain and a score-changing synthetic shortcut."""
from contextlib import closing
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import tempfile

from fixture import fixture


def run(where,build=False):
    with tempfile.TemporaryDirectory(prefix="historybranchreduced-native-") as folder:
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
    from range_order_control import answer,distances
    from historyfrontier_verify_control import raw
    chain=[(c,a),(a,base)]
    assert set(chain)<=set(hi) and (c,base) not in hi
    alt=chain+[(c,base)]
    assert set(distances(chain,c))==set(distances(alt,c))
    assert answer(chain,[c,base])==(2,base)
    assert answer(alt,[c,base])==(1,base)
    assert not raw(chain,[c,base],[1,base,1]) and raw(alt,[c,base],[1,base,1])
    print("acquired chain and synthetic edge change root cost and continued winner")
    # Preserve the ID order, project the two other vertices onto a new hub and root.
    hub,sink=sorted([b,z])
    leaves=[base,a,c]
    f=5
    fixed=[(hub,sink)]+[(i,hub) for i in leaves]+[(f,leaves[0]),(f,sink)]
    print("projected edges also in acquired DAG",sorted(set(fixed)&set(hi)))
    from itertools import product
    for flags in product([False,True],repeat=3):
        g=fixed+[(i,sink) for i,v in zip(leaves,flags,strict=True) if v]
        assert tuple(answer(g,[i,hub,f,f])[1]==sink for i in leaves)==flags
        assert all(answer(g,[i,hub,f])==(3,hub) for i in leaves)
    print("eight projected histories, one shared synthetic append")
    from historyboth_entry_control import view
    base_edges=fixed[:-2]
    varied=base_edges+[(leaves[0],sink)]
    w=[leaves[0],hub,f,f]
    for link in [[],[(f,sink)],[(f,leaves[0])],[(f,hub)]]:
        assert view(base_edges+link,w)==view(varied+link,w)
    before,after=(view(g+fixed[-2:],w) for g in [base_edges,varied])
    assert before==([f],hub,None) and after==([f],sink,None)
    print("projected binary witness differs only in the raw output")
    extra=[(f,hub),(f+1,f),(f+1,sink)]
    answers=set()
    for flags in product([False,True],repeat=3):
        g=base_edges+extra+[(i,sink) for i,v in zip(leaves,flags,strict=True) if v]
        row=[]
        for i,b in zip(leaves,flags,strict=True):
            w=[i,f+1]
            win=sink if b else hub
            assert view(g,w)==(w,win,win)
            row.append(win)
        answers.add(tuple(row))
    assert len(answers)==8
    print("eight reduced profiles with two shared synthetic sites")
