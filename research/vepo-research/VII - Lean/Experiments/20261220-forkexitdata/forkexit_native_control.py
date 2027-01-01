"""Inspect shortest exits on a fixture and on a simulated third branch."""
from contextlib import closing
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import tempfile

from fixture import fixture
from forkexit_controls import execute
from forkdual_root_control import pre, call, check, member, parse
from forkexit_minimum_control import nearest
from forkexit_family_control import variants


def run(where,build=False):
    with tempfile.TemporaryDirectory(prefix="forkexit-native-") as folder:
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
    # Reserve 0 before all old ranks, and 6 after all old ranks.
    i=base+1
    ids=[a+1,b+1,6]
    model=[(x+1,y+1) for x,y in hi]+[(6,i)]
    cases=[([a,b],hi,5,base,4),([b,c],hi,5,base,4)]
    extra=[(x+1,y+1) for x,y in hi if x not in [a,b]]
    cases.extend((ids,g+extra,7,i,3) for _,g in variants(ids,7,i,3))
    assert sorted(cases[2][1])==sorted(model)
    src=pre+"#eval do\n"+"".join(call(*p) for p in cases)
    lines=execute(where,src)
    assert len(lines)==4*len(cases)
    for j,p in enumerate(cases):
        chunk=lines[4*j:4*j+4]
        a1,a2,yes=check(iter(chunk),*p)
        xs,g,t,x,k=p
        assert yes==member(xs,g,x)==(j in [0,2])
        rows,raw=map(parse,chunk[:2])
        graph=g+[(u,v) for u,ps in rows for v in ps]
        hits=[nearest(graph,y,xs) for y in raw]
        assert hits==[{y} for y in xs]+[set(xs)-{y} for y in xs]+[set(xs)]*(k-len(xs))
        if j>=2:
            assert (a1[1]==i)==(j==2 or j>=6)
            assert (a2[1]==i)==(j<=5)
    print("2 fixture cases and 7 modeled cases with all nearest exits")
