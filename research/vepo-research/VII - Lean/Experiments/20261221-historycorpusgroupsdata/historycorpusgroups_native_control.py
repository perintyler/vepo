"""Project acquired edges to a common sink. Add two synthetic variants."""
from contextlib import closing
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import tempfile

from fixture import fixture


def run(where,build=False):
    with tempfile.TemporaryDirectory(prefix="historycorpusgroups-native-") as folder:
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
    from historycorpusdag_codes_control import profiles
    from historycorpusqueries_criterion_control import separate
    sites=[a,b,c,z]
    graphs=[[]]+[[(i,base)] for i in sites]
    assert [e in hi for g in graphs for e in g]==[True,True,False,False]
    single=profiles(graphs,sites,base,[{i} for i in sites])
    pooled=profiles(graphs,sites,base,[set(sites)])
    assert len(set(single))==5 and len(set(pooled))==2
    ts=[(x,False) for x in reversed(range(5))]+[(0,True)]
    assert separate(ts,single,range(4))
    for j in range(4):
        assert not separate(ts,single,[i for i in range(4) if i!=j])
    assert all(row!=pooled[0] for row in pooled[1:])
    print("four projected pair operations or one pooled operation identify the ranked base")
    from historycorpusgroups_width_control import binary
    rows=[profiles(graphs,sites,base,binary(sites,m)) for m in range(5)]
    assert [len(set(r)) for r in rows]==[1,2,4,5,5]
    print("five projected histories first separated with three grouped answers")
