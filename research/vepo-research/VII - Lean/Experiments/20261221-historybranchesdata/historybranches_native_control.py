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
    with tempfile.TemporaryDirectory(prefix="historybranches-native-") as folder:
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
