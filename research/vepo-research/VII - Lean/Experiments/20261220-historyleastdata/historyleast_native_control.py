"""Use acquired IDs and edges, with a modeled deletion between hidden IDs."""
from contextlib import closing
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import tempfile

from fixture import fixture
from historydag_cut_control import emit,answer,distances
from historyatomic_probe_control import separates


def run(where,build=False):
    with tempfile.TemporaryDirectory(prefix="historyleast-native-") as folder:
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
    assert set(hi)-set(alt)=={(a,base)}
    assert all(set(distances(g,x))&{b,c}=={x} for x in [b,c] for g in [hi,alt])
    assert answer(hi,[b,c])==(3,base) and answer(alt,[b,c]) is None
    from historyleast_controls import execute
    from ast import literal_eval
    t=[[b,b,c]]
    s=[[a,b,c],[b,b,b,c]]
    words=list(map(literal_eval,execute(where,f"""#eval do
  for k in [2,3] do IO.println ((shortest k {t} {s}).getD [])""")))
    assert [(len(set(w)),len(w)) for w in words]==[(2,4),(3,3)]
    lifted=[[[b,c,a][i] for i in w] for w in words]
    cases=[(w,w[0]) for w in words+lifted]
    rows=[]
    for (w,_),(g,h,*_) in zip(cases,emit(where,cases),strict=True):
        ids=sorted(set(w))
        rows.append([int(separates(g,h,ids,u)) for u in t+s])
    assert rows==[[0,0,1],[0,1,0]]*2
    print("least witnesses",words,"acquired ranks",lifted,"detection rows",rows)
