"""Keep the observed parent graph. Model doubling by subdividing each observed edge."""
from contextlib import closing
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import tempfile

from fixture import fixture
from historydag_cut_control import answer
from historyboth_entry_control import view
from historyjoin_path_control import emit,edges


def run(where,build=False):
    with tempfile.TemporaryDirectory(prefix="historyjoin-native-") as folder:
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
    doubled=[e for i,(x,y) in enumerate(hi,10) for e in [(x,i),(i,y)]]
    assert answer(hi,[b,c])==(3,base) and answer(doubled,[b,c])==(6,base)
    costs=[0]*5
    costs[c]=3
    case=([a,b,c],[b,c],list(range(5)),costs,20,3)
    first,second,q,r=next(emit(where,[case]))
    x,y=[view(g+edges(first+second),q) for g in [hi,doubled]]
    assert x==(r,20,base) and y==(r,20,20)
    assert answer(hi+edges(first+second),r)==(8,base)
    assert answer(doubled+edges(first+second),r)==(8,20)
    print("acquired ranks",case[0],"retained",case[1],"outcomes",x,y)
