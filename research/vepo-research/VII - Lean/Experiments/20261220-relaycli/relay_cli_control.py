"""Construct real incomparable merges. Score the observed graph independently of Vepo."""
from itertools import product
from pathlib import Path
import os
import json
import subprocess
import tempfile


from relay_price_control import best, cloned, clean, routes
from contextlib import closing
from collections import deque
import sqlite3


def fixture(root):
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
    old={2:root_id,0:change(root_id,"aa"),1:change(root_id,"bb")}
    h=[[(0,0),(2,1)],[(1,0),(2,1)]]
    print("old IDs",old,flush=True)
    for s in (3,4,5):
        p,tips=cloned(3,s,[0,1])
        assert clean(p,h)
        ids=old.copy()
        for x,ys in p.items():
            name=f"s{s}n{x}"
            if len(ys)==1:
                z=change(ids[ys[0]],name)
            else:
                v("compose",*(ids[y] for y in ys),"--as",name,"--fail-on-conflict")
                z=pin(name)
            assert z not in ids.values()
            ids[x]=z
        with closing(sqlite3.connect((root/".vepo/vepo.db").as_uri()+"?mode=ro",uri=True)) as db:
            graph={z:[a for a, in db.execute(
                "select parent_id from delta_parents where delta_id=?",(z,))] for z in ids.values()}
        model={2:[],0:[2],1:[2]}|p
        assert all(sorted(graph[ids[x]])==sorted(ids[y] for y in ys) for x,ys in model.items())
        def distances(x):
            d={x:0}
            queue=deque([x])
            while queue:
                i=queue.popleft()
                for y in graph[i]:
                    if y not in d:
                        d[y]=d[i]+1
                        queue.append(y)
            return d
        for xs in graph.values():
            if len(xs)==2:
                a,b=xs
                assert a not in distances(b) and b not in distances(a)
        l,r=(distances(ids[i]) for i in tips)
        assert all(ids[t] not in ps for t in tips for ps in graph.values())
        scores=sorted((l[j]+r[j],j) for j in l.keys()&r.keys())
        t=ids[3+s]
        assert (8,root_id) in scores and (4+s,t) in scores
        assert scores[0]==min((8,root_id),(4+s,t))
        abstract=best(routes(p,h),tips)
        assert abstract==((4+s,3+s) if s<4 else (8,2))
        late=max(old.values())<min(ids[i] for i in p)
        print("s",s,"stored graph",ids,"T",t,"late",late,"winner",scores[0],
              "matches abstract",ids[abstract[1]]==scores[0][1],flush=True)


def run(where,build=True):
    with tempfile.TemporaryDirectory(prefix="relay-native-") as root:
        fixture(Path(root))


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="relay-5-") as folder:
        run(Path(folder))
