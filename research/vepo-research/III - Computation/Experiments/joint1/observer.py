"""Replay a closed syntax observer on independently acquired, mutable Git storage."""
import argparse
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile

def require(test, actual):
    if not test:
        raise AssertionError(actual)

class Observer:
    def __init__(self, binary, root):
        self.binary = binary
        self.root = root
        self.calls = self.requests = self.occurrences = 0
        self.env = dict(os.environ, HOME=str(root), GIT_CONFIG_NOSYSTEM="1",
                        GIT_AUTHOR_NAME="Test", GIT_AUTHOR_EMAIL="test@example.invalid",
                        GIT_COMMITTER_NAME="Test", GIT_COMMITTER_EMAIL="test@example.invalid",
                        GIT_AUTHOR_DATE="2000-01-01T00:00:00Z", GIT_COMMITTER_DATE="2000-01-01T00:00:00Z")
        for name in list(self.env):
            if name.startswith("GIT_") and name not in {"GIT_CONFIG_NOSYSTEM","GIT_AUTHOR_NAME",
                "GIT_AUTHOR_EMAIL","GIT_COMMITTER_NAME","GIT_COMMITTER_EMAIL","GIT_AUTHOR_DATE","GIT_COMMITTER_DATE"}:
                self.env.pop(name)
        for name in ("VEPO_SLOT_DIR","VEPO_REPO","VEPO_TASK","VEPO_DELTA"):
            self.env.pop(name,None)

    def run(self, *args, data=None):
        return subprocess.run(args, cwd=self.root, env=self.env, input=data, text=True,
                              capture_output=True, check=True, timeout=30).stdout.strip()

    def cli(self, *args, data=None):
        require(self.calls<99,"subprocess limit")
        self.calls+=1
        return self.run(self.binary,"-C",self.root,*args,data=data)

    def read(self, name, path="a.rs"):
        return json.loads(self.cli("read",name,path,"--json"))

    @contextmanager
    def stream(self):
        require(self.calls<99,"subprocess limit")
        self.calls+=1
        with subprocess.Popen([self.binary,"-C",self.root,"syntax","--stream"],cwd=self.root,
                              env=self.env,stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as p:
            def ask(ids, paths):
                require(self.requests<64,"request limit")
                self.requests+=1
                self.occurrences+=len(ids)*len(paths)
                p.stdin.write(json.dumps(dict(deltas=ids,paths=paths))+"\n")
                p.stdin.flush()
                line=p.stdout.readline()
                require(line,"unexpected stream EOF")
                row=json.loads(line)
                if "report" in row:
                    require([o["delta_id"] for o in row["report"]["results"]]==ids,row)
                return row
            try:
                yield ask
            finally:
                p.stdin.close()
                require(p.wait(timeout=10)==0,"stream exit")
                require(not p.stdout.read(),"extra output")

    def fresh(self, ids, paths):
        with self.stream() as ask:
            return ask(ids, paths)

    def compare(self, ask, ids, paths):
        actual=ask(ids,paths)
        cold=self.fresh(ids,paths)
        singles=[self.fresh([i],paths) for i in ids]
        require(actual["report"]==cold["report"],(actual,cold))
        reference={"tool":"tree-sitter","results":[s["report"]["results"][0] for s in singles]}
        require(actual["report"]==reference,(actual,reference))
        return dict(warm=actual,cold_parses=cold["parses"],single_parses=sum(s["parses"] for s in singles))

    def setup(self):
        git=lambda *a:self.run("git",*a)
        git("init","-qb","main")
        (self.root/"a.rs").write_text("fn broken(\n")
        (self.root/"b.rs").write_text("fn same() {}\n")
        git("add","a.rs","b.rs")
        git("update-index","--chmod=+x","b.rs")
        git("commit","-qm","typed")
        self.cli("init")
        self.cli("new","left")
        (self.root/"marker").write_text("different commit\n")
        git("add","marker")
        git("commit","-qm","next")
        self.cli("new","right")
        left,right=[self.read(n)["delta_id"] for n in ("left","right")]
        require(left!=right,(left,right))
        for branch in ("x","y"):
            self.cli("fork",right,branch)
            self.cli("edit",branch,branch+".txt","--expected-delta-id",right,"--stdin",data=branch)
        self.cli("compose","x","y","--as","xy","--fail-on-conflict")
        self.base=right
        right=self.read("xy")["delta_id"]
        for branch in ("x","y"):
            item=self.read(right,branch+".txt")
            require(item["content"]==branch and not item["executable"],item)
        oid=git("rev-parse","HEAD:b.rs")
        return left,right,self.root/".git"/"objects"/oid[:2]/oid[2:]

    def loss(self,left,right,loose):
        ids=[left,right,left]
        paths=["a.rs","b.rs","a.rs"]
        for i in ids[:2]:
            for path,content,mode in [("a.rs","fn broken(\n",False),("b.rs","fn same() {}\n",True)]:
                row=self.read(i,path)
                require((row["delta_id"],row["content"],row["executable"])==(i,content,mode),row)
        phases={}
        original=loose.read_bytes()
        with self.stream() as ask:
            phases["before"]=self.compare(ask,ids,paths)
            loose.unlink()
            try:
                phases["loss"]=self.compare(ask,ids,paths)
            finally:
                loose.write_bytes(original)
            phases["restored"]=self.compare(ask,ids,paths)
            phases["absent"]=self.compare(ask,ids,["a.rs","absent.rs","b.rs"])
            invalid=ask(ids,["unknown.xyz"])
            require(invalid==self.fresh(ids,["unknown.xyz"]) and "unsupported syntax language" in invalid["error"],invalid)
            phases["unsupported"]=invalid
        before=phases["before"]["warm"]["report"]
        require(before==phases["restored"]["warm"]["report"],phases)
        for row in before["results"]:
            require(row["status"]=="parse_error" and [f["path"] for f in row["files"]]==paths,row)
            require([f["executable"] for f in row["files"]]==[False,True,False],row)
            require(row["files"][0]==row["files"][2] and row["files"][0]["issue"] and not row["files"][1]["issue"],row)
        for phase,expected in (("loss","missing Git object"),("absent","missing file absent.rs")):
            for row in phases[phase]["warm"]["report"]["results"]:
                require(row["status"]=="unavailable" and expected in row["error"] and "files" not in row,row)
        return phases

    def switches(self):
        names=[f"s{i}.rs" for i in range(4)]
        rows=[]
        for mask in range(16):
            label=f"m{mask}"
            self.cli("fork",self.base,label)
            edits=[dict(path=name,content=f"fn f{i}() {{}}\n",expected_digest="<missing>")
                   for i,name in enumerate(names) if mask>>i&1]
            if edits:
                initial=self.base
                self.cli("edit",label,"--expected-delta-id",initial,"--batch","-",data=json.dumps(edits))
            id_=self.read(label)["delta_id"]
            row=self.fresh([id_],names[:3])
            expected=3 if mask&7==7 else 0
            require(row["parses"]==expected,row)
            outcome=row["report"]["results"][0]
            require(outcome["status"]==("clean" if expected else "unavailable"),row)
            if not expected:
                missing=next(names[i] for i in range(3) if not mask>>i&1)
                require("missing file "+missing in outcome["error"],row)
            rows.append(row)
        coefficient=sum((-1)**(3-m.bit_count())*rows[m]["parses"] for m in range(8))
        require(coefficient==3 and not any(rows[m]["parses"] for m in range(16) if m.bit_count()<=2),rows)
        return rows

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("binary",type=Path)
    parser.add_argument("--raw",type=Path)
    args=parser.parse_args()
    binary=args.binary.resolve(strict=True)
    with tempfile.TemporaryDirectory(prefix="ordered-observer-") as folder:
        obs=Observer(binary,Path(folder))
        left,right,path=obs.setup()
        phases=obs.loss(left,right,path)
        switches=obs.switches()
        raw=dict(phases=phases,switches=switches)
        # Assign injective labels in first-observation order. Keep equality structure.
        labels={}
        def normalize(value):
            if isinstance(value,list): return [normalize(v) for v in value]
            if isinstance(value,dict):
                return {k:labels.setdefault(v,f"id{len(labels)}") if k=="delta_id" else normalize(v)
                        for k,v in value.items()}
            if isinstance(value,str): return value.replace(folder,"<fixture>")
            return value
        result=normalize(raw)
        if args.raw:
            args.raw.write_text(json.dumps(dict(version=obs.cli("--version"),
                sha256=hashlib.sha256(binary.read_bytes()).hexdigest(),observed=raw),indent=2)+"\n")
        require(obs.calls<100 and obs.requests<=64,(obs.calls,obs.requests))
        result["accounting"]=dict(stream_requests=obs.requests,path_occurrences=obs.occurrences,observer_cli_processes=obs.calls-int(bool(args.raw)))
        print(json.dumps(result,indent=2,sort_keys=True))

if __name__=="__main__":
    main()
