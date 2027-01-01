"""Check both old branch costs using disposable rank pairs."""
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
    with tempfile.TemporaryDirectory(prefix="historydeepdag-native-") as folder:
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
    from historydeepdag_edges_control import graphs
    from historydeepdag_binary_control import compare
    from historylong_distance_control import schedules
    for (x,y),(d,h,g) in zip([(c,base),(b,base),(z,a)],graphs(where,[1,2,3]),strict=True):
        for fresh,edges in schedules(d):
            for i in [0,1]+fresh:
                for j in [0,1]+fresh:
                    if i!=j:
                        names={x:i,y:j}
                        w=[names[x],names[y]]
                        assert view(h+edges,w)==view(g+edges,w)
        compare(d,h,g)
        print("rank pair",x,y,"agrees through",d,"separated above cap")
