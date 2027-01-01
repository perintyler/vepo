"""Use acquired IDs and edges, with explicitly modeled shortcut and deletion."""
from contextlib import closing
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import tempfile

from fixture import fixture
from historycaps_law_control import verify,answer


def run(where,build=False):
    with tempfile.TemporaryDirectory(prefix="forkpareto-native-") as folder:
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
    short=hi+[(c,base)]
    cut=[e for e in hi if e!=(c,a)]
    assert answer(hi,[b,c])==(3,base)
    assert answer(short,[b,c])==(2,base)
    assert answer(cut,[b,c]) is None
    verify(where,[hi,short,cut],5,[b,c,z],[(2,2),(2,3),(3,3)])
    print("pure winner unchanged by shortcut, threshold costs distinguish all three")
