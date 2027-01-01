"""Model a change in visible reach on acquired parent edges."""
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
    with tempfile.TemporaryDirectory(prefix="historyold-native-") as folder:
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
    from historyold_decide_control import diagnostic
    from historyold_raw_control import check
    from historyold_controls import execute
    w=[a,b,c]
    t=[[a,b]]
    assert diagnostic(where,t,[w])==(False,w)
    assert execute(where,f"#eval good 2 {t} {[w]}")==["true"]
    assert execute(where,f"#eval HistorySolver.accept 2 {t} {[w]}")==["false"]
    check(where,t,w)
    assert diagnostic(where,[[a,a]],[w])==(True,w)
    assert view(hi,[c,base,7])[0]!=view(alt,[c,base,7])[0]
    print("rank triple",w,"old-only bound three, reach bound two")
