"""Replay erasures and flips over all acquired edges."""
from contextlib import closing
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import tempfile

from fixture import fixture
from forknoise_controls import execute
from forknoise_fixed_control import pre as logs, trial, show, lean, script
from forkgate_sparse_control import score
from forkpool_fan_control import parse
from forkone_rows_control import pre, call, member


def run(where,build=False):
    with tempfile.TemporaryDirectory(prefix="forknoise-native-") as folder:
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
    rival=model+[(b+1,0),(6,0)]
    missing=[p for p in model if p!=(a+1,i)]
    crossing=model+[(a+1,b+1)]
    cases=[([a,b],hi,5,base,3,False),([b,c],hi,5,base,3,False)]
    cases.extend((ids,g,7,i,4,False) for g in [model,missing,rival,crossing])
    src=pre.replace(":= program ",":= ForkOne.program ")+logs+"#eval do\n"
    tests=[]
    for args in cases:
        xs,g,t,i,h,cy=args
        src+=call(*args)
        items=[]
        for fixed in (False,True):
            for mask in ("","?x","x...?"):
                src+=f"  IO.println (renderLog (ReplyCost.run {xs} {g} {t} {i} {h} false {lean(fixed)} 1 1 {script(mask)}))\n"
                items.append((fixed,mask))
        tests.append(items)
    print(src)
    lines=iter(execute(where,src))
    lengths=[]
    for (xs,g,t,i,h,cy),items in zip(cases,tests,strict=True):
        n=int(next(lines))
        bits=parse(next(lines))
        es=g[:]
        for bit in bits:
            rows,tips=parse(next(lines)),parse(next(lines))
            s=score(es,rows,tips)
            assert bit==(min(s,key=lambda x:(s[x],x),default=None)==i)
            es.extend((a,y) for a,ps in rows for y in ps)
        assert len(bits)==n and all(bits)==member(xs,g,i)
        for fixed,mask in items:
            result=trial(bits,1,1,fixed,mask)
            assert result[0]==all(bits) and next(lines)==show(result)
            lengths.append(len(result[1]))
    assert not list(lines)
    print(lengths)
    print("36 modeled logs from native data and variants")
