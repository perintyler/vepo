"""Model cooperation on three worlds using the acquired rank order."""
from contextlib import closing
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import tempfile

from fixture import fixture
from historydag_cut_control import emit,answer,distances
from historyatomic_probe_control import separates,patterns


def run(where,build=False):
    with tempfile.TemporaryDirectory(prefix="historyatomic-native-") as folder:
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
    left,right,both=patterns[1:4]
    assert all(separates(hi,alt,[b,c],u) for u in [left,right,both])
    cases=[([b,b,c],b),([a,a,a,z],a)]
    (g,h,*_),(i,j,*_)=emit(where,cases)
    # Keep the four visible labels. Sort the interiors in disjoint blocks.
    def relabel(full,part,vis,start):
        tail=sorted({x for edge in full for x in edge}-set(vis))
        ids={x:start+r for r,x in enumerate(tail)}
        def change(es):
            return [(ids.get(x,x),ids.get(y,y)) for x,y in es]
        return change(full),change(part),start+len(tail)
    g,h,n=relabel(g,h,[b,c],5)
    i,j,_=relabel(i,j,[a,z],n)
    ids=[a,b,c,z]
    worlds=[g+i,h+i,g+j]
    matrix=[[separates(worlds[u],worlds[v],ids,t) for t in [left,right,both]]
            for u,v in [(0,1),(0,2),(1,2)]]
    assert matrix==[[True,False,True],[False,True,True],[True,True,True]]
    print("three modeled worlds with four acquired ranks",matrix)
