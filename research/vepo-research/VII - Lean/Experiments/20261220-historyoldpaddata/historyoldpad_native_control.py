"""Place chains over surviving pairs in the acquired graph and a synthetic deletion."""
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
    from historyoldpad_arrange_control import chain,observe
    from historyoldpad_controls import execute
    from itertools import permutations
    n=0
    for h in (hi,alt):
        rows={x:distances(h,x) for x in range(len(ix))}
        for w in permutations(rows,2):
            if len(observe(rows,w)[0])<2:
                continue
            for d in range(4):
                v,g,top,result=chain(rows,w,d)
                r,_,y=observe(g,v)
                assert r==([100]+top[1:] if d else top)
                assert y==(None if result is None else (result[0]+d,result[1]))
                n+=1
    src=f"""#eval HistoryHorizon.enough 0 2 {[[a,b,c]]} {[[c,base]]}
#eval HistoryHorizon.enough 1 2 {[[a,b,c]]} {[[c,base]]}"""
    assert n and execute(where,src)==["false","true"]
    print(n,"ranked chain controls and two reach checks")
