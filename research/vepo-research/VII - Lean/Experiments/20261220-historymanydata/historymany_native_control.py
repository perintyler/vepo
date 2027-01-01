"""Add synthetic branching on acquired ranks."""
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
    from historymany_schedule_control import extend
    from historymutual_center_control import table
    from historymutual_max_control import observe
    from historymany_controls import execute
    from itertools import permutations
    src=""
    n=0
    for x,y in permutations(range(5),2):
        w=[x,y]
        u=[x,x,y]
        e=[(100,x),(100,y)]
        h,g=[extend(table(w,on),[100],e) for on in [True,False]]
        assert observe(h,w)!=observe(g,w)
        for i,j in permutations([x,y,100],2):
            assert observe(h,[i,i,j])==observe(g,[i,i,j])
            n+=1
        src+=f"#eval HistoryUnarySolve.minimum 2 {[u]} {[w]}\n"
    assert execute(where,src)==["some 2"]*20
    print(n,"branching agreements on rank inputs and 20 minimum checks")
