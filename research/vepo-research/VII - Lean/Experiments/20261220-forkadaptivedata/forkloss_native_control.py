"""Play adaptive and fixed classifiers over all acquired edges."""
from contextlib import closing
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import tempfile

from fixture import fixture
from forkloss_controls import execute
from forkloss_early_control import pre, call, check, answer
from forkloss_fixed_control import pre as fixed, checkFixed


def run(where,build=False):
    with tempfile.TemporaryDirectory(prefix="forkloss-native-") as folder:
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
    ids=[a,b]
    assert answer(hi,ids)==(2,base)
    cases=[(ids,5,base,3,2,g,m) for g in [hi,hi+[(a,b)]] for m in [[],[True,True],[False,True,True]]]
    src=pre+fixed+"#eval do\n"
    for p in cases:
        src+=call(*p)+call(*p).replace("inspectTrials","fixedTrial")
    print("full order",ranks,"edges",hi,"ports",ids,"base",base)
    print(src)
    out=execute(where,src)
    for x,y,value,p in zip(out[::3],out[1::3],out[2::3],cases,strict=True):
        length=check(x,y,*p)
        assert checkFixed(value,*p)==(p[5]==hi) and value==x
        print("mask",p[-1],"class",value,"adaptive",length,"fixed",6,y)
    print("six paired outcomes on full and visibly extended data")
