"""Use acquired names in a synthetic DAG with one marked exposed route."""
from contextlib import closing
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import tempfile

from fixture import fixture
from historydag_cut_control import distances
from historyboth_entry_control import view


def run(where,build=False):
    with tempfile.TemporaryDirectory(prefix="historybridge-native-") as folder:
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
    assert base in distances(hi,c) and base not in distances(alt,c)
    assert view(hi,[c,base])!=view(alt,[c,base])
    from historybridge_route_control import graphs,answer
    w=[b,b,c]
    (x,y,s,center,d,l,t),=graphs(where,[(w,b,c)])
    assert distances(x,b)[c]==distances(y,b)[c]==l
    assert distances(x,c)[center]==4 and center not in distances(y,c)
    assert answer(x,w)==(12,center) and answer(y,w)[0]==12 and answer(y,w)[1]>center
    assert view(x,[b,c])==view(y,[b,c]) and view(x,w)!=view(y,w)
    print("synthetic DAG ranks",w,"bridge length",l,"hidden edge",(s,center),"tie switches",answer(x,w),answer(y,w))
