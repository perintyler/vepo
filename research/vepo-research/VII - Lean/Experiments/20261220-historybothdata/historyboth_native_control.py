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
from historyboth_entry_control import view,schedules
from itertools import product


def run(where,build=False):
    with tempfile.TemporaryDirectory(prefix="historyboth-native-") as folder:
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
    rename={0:b,1:c,5:20,6:21,7:22}
    n=0
    for edges in schedules():
        fresh=[(rename[i],rename[j]) for i,j in edges]
        for w in product(rename.values(),repeat=3):
            assert view(hi+fresh,w)==view(doubled+fresh,w)
            n+=1
    paths=[(31,30),(32,31),(33,30),(34,33)]
    branch=paths+[(35,b),(35,32),(36,c),(36,34)]
    assert answer(hi+branch,[35,36])==(5,base)
    assert answer(doubled+branch,[35,36])==(6,30)
    print(n,"unary observations on ranks, binary changes",base,"to",30)
