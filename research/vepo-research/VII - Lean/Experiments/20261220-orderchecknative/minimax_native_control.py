"""Check ordered depths against disposable parent rows in their acquired rank order."""
from contextlib import closing
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import tempfile

from fixture import fixture
from minimax_controls import execute
from minimax_test_control import bins
from ranked_shape_control import graph, packet
from ranked_depth_control import minimum
from range_order_control import answer


def run(where,build=False):
    with tempfile.TemporaryDirectory(prefix="minimax-native-") as folder:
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
    src="open Envelope.AuditWalk Envelope.WalkLayers\n"
    assert answer(hi,ids)==(2,base)
    src+=f"example : choose (book {hi} {ids}) {ids}=some ({base},2) := by decide +kernel\n"
    projected=[e for e in hi if e[0] in ids]
    assert sorted(projected)==sorted(graph(ids,5,base))
    bits=[]
    for x,y in [(a,b),(b,a)]:
        w=[5,10]
        ext=packet(x,y,5,2)
        actual=answer(hi+ext,w)
        assert actual==answer(projected+ext,w)==(5,min(x,base))
        col=[]
        for g,i in [(hi,base)]+[(graph(ids,5,i),i) for i in worlds]:
            result=answer(g+ext,w)
            assert result==(5,min(x,i))
            bit=x<=i
            col.append(bit)
            src+=f"example : Panel.bit {g+ext} ⟨{w},{x},5⟩={str(bit).lower()} := by decide +kernel\n"
        bits.append(col)
    need=minimum(ids,worlds)
    assert need in [2,3]
    src+=f"example : can {ids} {need} {worlds}=true := by decide +kernel\n"
    src+=f"example : can {ids} {need-1} {worlds}=false := by decide +kernel\n"
    sizes=bins(ids,worlds)
    src+=f"example : counts {ids} {worlds} = {sizes} := by decide +kernel\n"
    src+=f"example : trials {ids} {worlds} 2 = {need+2} := by decide +kernel\n"
    print("groups",sizes,"marked loss budget two",need+2)
    print("native order",ranks,"edges",hi,"ports",ids,"real parent",base,"model worlds",worlds)
    print(src)
    assert execute(where,src)==[]
    print("ten augmented rank bits",bits,"adaptive depth",need,"fixed depth",len(worlds)-1)
