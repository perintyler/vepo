"""Instantiate a Lean parent packet in a new disposable Vepo repository."""
from pathlib import Path
import os
import json
import subprocess
import tempfile
import sqlite3
from contextlib import closing

from emit_loss_control import compile_loss, augment, winner
from emit_check_control import check
from walk_local_control import distances


def fixture(root,where):
    env={k:v for k,v in os.environ.items() if not k.startswith(("VEPO_","GIT_"))}
    env.update(GIT_AUTHOR_NAME="Test",GIT_COMMITTER_NAME="Test",
               GIT_AUTHOR_EMAIL="test@example.invalid",GIT_COMMITTER_EMAIL="test@example.invalid",
               GIT_AUTHOR_DATE="2020-01-01T00:00:00Z",GIT_COMMITTER_DATE="2020-01-01T00:00:00Z",
               GIT_CONFIG_NOSYSTEM="1",GIT_CONFIG_GLOBAL=os.devnull)
    def cmd(*args,data=""):
        p=subprocess.run(args,input=data,cwd=root,env=env,capture_output=True,text=True,timeout=30)
        if p.returncode:
            raise RuntimeError(args,p.returncode,p.stdout,p.stderr)
        return p.stdout.strip()
    def v(*args,data=""):
        return cmd("vepo",*args,data=data)
    def pin(name):
        r=json.loads(v("read",name,"marker","--json"))
        assert r["content"]=="stable\\n"
        return r["delta_id"]
    def change(parent,name):
        v("fork",parent,name)
        v("edit",name,name+".txt","--expected-delta-id",parent,"--stdin","-m",name,data=name+"\\n")
        z=pin(name)
        r=json.loads(v("read",z,name+".txt","--json"))
        assert r["delta_id"]==z and r["content"]==name+"\\n"
        return z

    cmd("git","init","-q","-b","main")
    (root/"marker").write_text("stable\\n")
    cmd("git","add","marker")
    oid=cmd("git","commit-tree",cmd("git","write-tree"),"-m","fixture")
    cmd("git","update-ref","refs/heads/main",oid)
    print(v("--version"),oid,flush=True)
    v("init")
    v("new","base")
    root_id=pin("base")
    names=[root_id,change(root_id,"aa"),change(root_id,"bb")]
    ids=dict(enumerate(sorted(names)))
    base,a,b=map(sorted(names).index,names)
    hi=[(a,base),(b,base)]
    lo=[(a,base)]
    p=compile_loss(where,lo,hi,[a,b])
    rows,tips,target=p
    assert target==base
    for x,ys in rows:
        name=f"fresh{x}"
        if len(ys)==1:
            z=change(ids[ys[0]],name)
        else:
            v("compose",*(ids[y] for y in ys),"--as",name,"--fail-on-conflict")
            z=pin(name)
        assert z not in ids.values()
        ids[x]=z
    with closing(sqlite3.connect((root/".vepo/vepo.db").as_uri()+"?mode=ro",uri=True)) as db:
        db.execute("BEGIN")
        graph=[(z,y) for z in ids.values() for y, in db.execute(
            "select parent_id from delta_parents where delta_id=?",(z,))]
    print("IDs",ids,"parents",graph,flush=True)
    assert sorted(graph)==sorted((ids[x],ids[y]) for x,y in augment(hi,p))
    reverse={z:x for x,z in ids.items()}
    old=(ids[b],ids[base])
    for es,model in [(graph,hi),([e for e in graph if e!=old],lo)]:
        ds=[distances(es,ids[t]) for t in tips]
        shared=set.intersection(*(set(d) for d in ds))
        observed=sorted((sum(d[z] for d in ds),z) for z in shared)
        print("profile",observed)
        n,z=observed[0]
        assert all(m>n for m,_ in observed[1:])
        assert (n,reverse[z])==winner(model,p)
        assert (z==ids[base])==(model==hi)
    check(where,lo,hi,p)
    print(len(rows),"fresh rows,",len(graph),"native edges,",len(tips),"tips, projection separated")


def run(where,build=False):
    with tempfile.TemporaryDirectory(prefix="printed-native-") as folder:
        fixture(Path(folder),where)
