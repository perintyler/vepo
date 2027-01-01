"""Recognize a disposable Vepo fork and separate a synthetic long path."""
from contextlib import closing
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import tempfile

from fixture import fixture
from forkclass_controls import execute
from ast import literal_eval
from range_order_control import answer


def run(where,build=False):
    with tempfile.TemporaryDirectory(prefix="forkclass-native-") as folder:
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
    long=hi+[(a,5),(5,6),(6,7),(7,b)]
    cases=[hi,hi+[(base,base)],long,[(a,base),(b,5),(5,base)]]
    src="""def readClass (ids : Word) (es : Edges) (xs : Word) : IO Unit := do
  IO.println (classify ids es 5 xs)
  for i in xs do
    IO.println ((distinguish ids es 5 i).getD [])
#eval do
"""
    for g in cases:
        src+=f"  readClass {ids} {g} {worlds}\n"
    print("full order",ranks,"edges",hi,"ports",ids,"base",base,"models",worlds)
    print(src)
    out=execute(where,src)
    assert len(out)==5*len(cases)
    for j,g in enumerate(cases):
        label=literal_eval(out[5*j])
        assert label==([base] if j<2 else [])
        print("classification",label,"witnesses",out[5*j+1:5*j+5])
        for i,line in zip(worlds,out[5*j+1:5*j+5],strict=True):
            word=literal_eval(line)
            if i in label:
                assert word==[]
                continue
            want=4+int(base<b) if j==2 and i==base else 2
            assert len(word)==want and set(word)==set(ids)
            assert answer(g,word)!=(None if i==5 else (want,i))
    assert answer(long,ids)==(2,base)
    print("16 classes checked, path witness length",4+int(base<b))
