"""Compare assignment and scores on an acquired DAG and a synthetic deletion."""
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
    with tempfile.TemporaryDirectory(prefix="historyinfinite-native-") as folder:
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
    from historyaliases_roots_control import aliases
    from historyaliases_paths_control import check
    from historyaliases_controls import execute
    from itertools import permutations
    pairs=list(permutations(range(len(ranks)),2))
    src=""
    for x,y in pairs:
        u=[0,1,2,2]
        v,e=aliases(u,{0:x,1:y,2:x})
        for h in (hi,alt):
            check(h,[x,y,x,x],v,e)
        src+=f"#eval HistoryMutual.candidate 1 {u} {[x,x,x,y]}\n"
    assert execute(where,src)==["true"]*len(pairs)
    print(2*len(pairs),"ranked score checks and",len(pairs),"positive candidate checks")
