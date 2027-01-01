"""Use acquired ranks for filtered predictions under tight fresh budgets."""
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
    from historypadding_split_control import padding
    from historypadding_winner_control import verify
    from historypadding_controls import execute
    from itertools import permutations
    src=""
    n=0
    for x,y in permutations(range(5),2):
        u=[c,a,b,z,c]
        w=[x,y]
        for d in (2,3,4):
            test=padding(u,w,d)
            assert test is not None
            for h in (hi,alt):
                verify(h,w,test)
                n+=1
            src+=f"#eval HistoryMutual.candidate {d} {u} {w}\n"
    assert execute(where,src)==["true"]*(n//2)
    print(n,"ranked filtered checks with zero, one and two old padding symbols")
