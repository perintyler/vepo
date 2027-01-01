"""Extract real ancestry, rank native IDs and prove concrete results by kernel reduction."""
from contextlib import closing
import json
import os
from pathlib import Path
import re
import sqlite3
import subprocess
import tempfile

from ballot_native_control import fixture, cloned
from walk_choice_control import prove, bundle
from walk_controls import execute


def extract(root,case,s,w):
    env={k:v for k,v in os.environ.items() if not k.startswith(("GIT_","VEPO_"))}
    def read(name):
        r=json.loads(subprocess.check_output(["vepo","read",name,"marker","--json"],
                     cwd=root,env=env,text=True,timeout=30))
        assert r["content"]==r"stable\n" and re.fullmatch("[0-9a-f]{64}",r["delta_id"])
        return r["delta_id"]
    model,tips=cloned(3,s,w)
    ids={x:read(f"b{case}n{x}") for x in model}
    ids.update({0:read("aa"),1:read("bb"),2:read("base")})
    assert len(set(ids.values()))==len(ids)
    names=sorted(ids.values())
    assert names==sorted(names,key=lambda x:bytes.fromhex(x))
    index={v:i for i,v in enumerate(names)}
    with closing(sqlite3.connect((root/".vepo/vepo.db").as_uri()+"?mode=ro",uri=True)) as db:
        db.execute("BEGIN")
        es=sorted((index[v],index[p]) for v in names for p, in db.execute(
            "select parent_id from delta_parents where delta_id=?",(v,)))
    assert es==sorted((index[ids[x]],index[ids[y]]) for x,ps in
                      (model|{0:[2],1:[2],2:[]}).items() for y in ps)
    word=[index[ids[x]] for x in tips]
    print("extracted",case,"ordered IDs",names,flush=True)
    return es,word


def run(where,build=False):
    with tempfile.TemporaryDirectory(prefix="walk-kernel-") as folder:
        root=Path(folder)
        fixture(root)
        for case,(s,w) in enumerate([(7,[0,1]*2),(9,[0,1]*2),(5,[0]*4),(3,[0]*2),(4,[0,1])]):
            es,word=extract(root,case,s,w)
            ds=bundle(es,word)
            ds[0][1].remove((word[0],0))
            src=prove(es,word,case)
            src+=f"theorem corrupt{case} : submit {es} {word} {ds} = none := by decide +kernel\n"
            src+=f"#print axioms corrupt{case}\n"
            print(src,flush=True)
            out=execute(where,src)
            assert len(out)==2 and all("does not depend on any axioms" in s for s in out),out
            print(case,len(es),"edges, checked",out,flush=True)
