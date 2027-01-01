"""Compare both child orientations on the acquired graph and a synthetic deletion."""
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
    from forkexit_family_control import observe
    from historyacyclic_controls import execute
    from itertools import permutations
    labels=[]
    for h in (hi,alt):
        for x,y in permutations(range(len(ix)),2):
            if y in distances(h,x):
                continue
            labels.append([x,y])
            t=observe(h,[x,y])[1]
            top,_,r=observe(h+[(5,x)],[5,5,y])
            assert top==[5,y]
            assert r==(None if t is None else (t[0]+1,t[1]))
    src=f"""def pairs : List Word := {labels}
#eval pairs.all fun w => [w[0]!,w[0]!,w[1]!].eraseDups == w"""
    assert execute(where,src)==["true"]
    print(len(labels),"ranked orientations agree with deduplication and score offset")
