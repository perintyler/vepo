"""Use acquired IDs and edges, with a modeled deletion between hidden IDs."""
from contextlib import closing
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import tempfile

from fixture import fixture
from historydag_cut_control import emit,answer,distances
from historyatomic_probe_control import separates


def run(where,build=False):
    with tempfile.TemporaryDirectory(prefix="historyrefine-native-") as folder:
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
    alt=[e for e in hi if e!=(a,base)]
    assert set(hi)-set(alt)=={(a,base)}
    assert all(set(distances(g,x))&{b,c}=={x} for x in [b,c] for g in [hi,alt])
    assert answer(hi,[b,c])==(3,base) and answer(alt,[b,c]) is None
    from historyinterface_cap_control import project
    from historyrefine_policy_control import main
    ids=[b,c]
    w=[0,0,1,2,3]
    raw=main(project([w],2,raw=True),2)
    simple=main(project([[0,1,2,3]],2),2)
    full=main(project([w],2),2)
    assert raw=={(1,4),(2,3)} and simple=={(1,2),(1,3)}
    assert full==raw|simple and len(full)==4
    cases=[([b]*i+[c]*j,b) for i,j in sorted(full)]
    rows=[]
    for (u,_),(g,h,*_) in zip(cases,emit(where,cases),strict=True):
        row=[separates(g,h,ids,v) for v,_ in cases]
        assert row==[u==v for v,_ in cases]
        rows.append(row)
    print("acquired ranks",ids,"raw",sorted(raw),"filtered",sorted(simple),"independent",len(rows))
