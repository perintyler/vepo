"""Rescore generated strategy packets using every acquired edge."""
from contextlib import closing
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import tempfile

from fixture import fixture
from keeptrial_controls import execute
from keeptrial_trace_control import check, pre, call
from ast import literal_eval
from range_order_control import answer


def run(where,build=False):
    with tempfile.TemporaryDirectory(prefix="keeptrial-native-") as folder:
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
    ids=[a,b]
    worlds=[i for i in range(6) if i not in ids]
    assert answer(hi,ids)==(2,base)
    masks=[[],[True],[True,True],[False,True,True]]
    cases=[(ids,5,worlds,es,m,base) for es in [hi,hi+[(base,base)]] for m in masks]
    src=pre+"#eval do\n"
    for case in cases:
        src+=call(*case[:-1])
        src+=f"  IO.println (identify {ids} 5 {worlds} 2 commit {case[3]} {str(case[4]).lower()})\n"
    src+=f"  IO.println (identify {ids} 5 {worlds} 2 commit {hi+[(a,b)]} [])\n"
    print("full order",ranks,"edges",hi,"ports",ids,"base",base,"models",worlds)
    print(src)
    out=execute(where,src)
    assert len(out)==6*len(cases)+1 and out[-1]=="none"
    n=0
    for j,case in enumerate(cases):
        block=out[6*j:6*j+6]
        assert block[-1]==f"(some {base})"
        n+=check(block[:5],*case)
        print(case[4],block[0],block[-1])
    _,(record,_)=literal_eval(out[0])
    _,(tips,(edges,_))=record[1][0]
    before=answer(hi+edges,tips)
    after=answer(hi+edges+[tuple(tips)],tips)
    assert before[0]>1 and after==(1,tips[1])
    print("tip collision",before,after,"extra visible edge rejected")
    print(5*n,"attempts across",5*len(cases),"traces on acquired and self-loop graphs")
