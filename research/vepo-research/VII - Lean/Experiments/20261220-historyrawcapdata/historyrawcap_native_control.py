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
    with tempfile.TemporaryDirectory(prefix="historyrawcap-native-") as folder:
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
    from historyrawcap_gap_control import source
    from historyinterface_cap_control import project
    tests=[([b]+[c]*k,b) for k in [2,3,4]]
    for k,(g,h,*_) in enumerate(emit(where,tests),2):
        p=[([a]+[a]+[i for i in range(5) if i!=a][:k])]
        q=source(k+1,k)
        assert project(p,k,True)<=project(q,k)
        assert separates(g,h,[b,c],p[0])
        assert not any(separates(g,h,[b,c],w) for w in q)
    print("ordered ranks, three repeated-label gaps, each realized by a hidden deletion")
