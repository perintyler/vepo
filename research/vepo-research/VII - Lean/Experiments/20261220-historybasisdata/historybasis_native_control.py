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
from historybasis_list_control import items,indices,implies,N


def run(where,build=False):
    with tempfile.TemporaryDirectory(prefix="historybasis-native-") as folder:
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
    for t in [items[5],items[6]]:
        assert separates(hi,alt,[b,c],t)
    # A single yes/no agreement cannot return both comparison bits.
    cases=[([b,b,b,c],b),([a,b,c],a)]
    tests=[]
    for (w,_),(full,cut,*_) in zip(cases,emit(where,cases),strict=True):
        tests.append([len(set(u))>=2 and separates(full,cut,sorted(set(w)),u) for u in items])
    observations=set()
    for q in range(1<<N):
        bundled=tuple(not any(row[j] for j in indices(q)) for row in tests)
        observations.add(bundled)
        assert (not any(bundled))==implies(q,(1<<N)-1)
    assert len(observations)==4
    print("two answers can be packed into one four-valued reply outside the Boolean model")
