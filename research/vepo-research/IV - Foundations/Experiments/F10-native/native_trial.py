"""Native correctness trial on a disposable Vepo store. Run inside the pinned Slot."""
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from capacity import plans
from portfolio import Refused, Session

BASE = "d6036f206787580a4b0f6d8548b43e1579589ecf"
PIN = "b617c102c754cc0fbef32deb6acfd5fa5ad96a3eb0ccc7239f01d3f78b4c66a6"


def main():
    if not __debug__:
        raise RuntimeError("tests require assertions")
    commands = Counter()
    def count(event, args):
        if event == "subprocess.Popen":
            commands[Path(args[0]).name] += 1
            if commands.total() > 750:
                raise RuntimeError("subprocess budget")
    sys.addaudithook(count)
    root = Path.cwd()
    exe = Path(shutil.which("vepo")).resolve()
    assert hashlib.sha256(exe.read_bytes()).hexdigest() == PIN
    assert subprocess.check_output(["git", "rev-parse", "HEAD"]).decode().strip() == BASE
    assert (root/".git/objects").is_dir()
    env = os.environ.copy()
    for key in ["VEPO_DELTA","VEPO_TASK","VEPO_SLOT","VEPO_SLOT_DIR","VEPO_BASE_OID",
                "VEPO_LEASE_SOCK","VEPO_PORT_OFFSET"]:
        env.pop(key, None)
    assert not {"GIT_DIR","GIT_INDEX_FILE","GIT_WORK_TREE","GIT_COMMON_DIR"} & env.keys()
    print("python",sys.version.split()[0],"pin",PIN,"base",BASE)
    with tempfile.TemporaryDirectory(prefix="f10-") as temp:
        repo = Path(temp).resolve()
        assert ".vepo" not in repo.parts and repo != root
        setup = Counter()
        sessions = []
        def run(*args, data=None):
            setup[args[1]] += 1
            return subprocess.run(args, cwd=repo, env=env, check=True,
                                  input=data, capture_output=True).stdout
        def v(*args, data=None):
            return run(str(exe), *args, data=data)
        run("git","init","-q","-b","fixture")
        assert Path(run("git","rev-parse","--show-toplevel").decode().strip()).resolve()==repo
        (repo/".git/objects/info/alternates").write_text(str(root/".git/objects")+"\n")
        (repo/".git/HEAD").write_text(BASE+"\n")
        v("init")
        def tip(name):
            return json.loads(v("read",name,"vepo.toml","--json"))["delta_id"]
        def make(name, files, parent=None):
            if parent:
                v("fork",parent,name)
            else:
                v("new",name,"--base",BASE)
            ops = [{"path":p,"content":text} for p,text in files.items()]
            v("edit",name,"--batch","-","--expected-delta-id",tip(name),
              data=json.dumps(ops).encode())
            return tip(name)
        proposals = {}
        for i in range(7):
            path = f"case/proposal{i}.py"
            for bad in (0,1):
                files = {path:f"x{i} = " + ("(" if bad else str(i)) + "\n"}
                if i < 6:
                    for j in (range(3,6) if i<3 else range(3)):
                        files[f"case/edge{min(i,j)}-{max(i,j)}.txt"] = f"side {i}\n"
                proposals[i,bad] = (make(f"p{i}v{bad}",files),path)
        print("proposals",json.dumps(list(proposals.values())))
        def session(entries, legal):
            s = Session(repo,entries,legal,executable=str(exe),env=env)
            sessions.append(s)
            return s
        for indices in ((0,1,2,3,4,5),(0,1,2,6)):
            n = len(indices)
            pool = (1<<n)-1
            legal = [m for m in range(1<<n) if n==4 or not ((m & 7) and (m & 56))]
            budget = 4 if n==6 else 3
            adaptive = plans(legal,[1]*3)[pool]
            fixed = plans(legal,[budget])[pool]
            assert pool not in plans(legal,[1]*2)
            assert pool not in plans(legal,[budget-1])
            print("plans",n,adaptive,fixed)
            counts = {}
            for faults in [0]+[1<<j for j in range(n)]+[9]:
                entries = [proposals[i,(faults>>j)&1] for j,i in enumerate(indices)]
                for label in ["named","adaptive","fixed"]:
                    if faults==9 and (label=="fixed" or (n==4 and label=="adaptive")):
                        continue
                    s = session(entries,legal)
                    observed = (s.named(pool) if label=="named"
                                else s.binary(adaptive if label=="adaptive" else fixed))
                    if faults==9 and label=="adaptive":
                        assert observed in (1,8)
                        print("alias",faults,observed)
                    else:
                        assert observed==faults
                    assert s.counts["bound_targets"]==s.counts["syntax"]
                    assert s.counts["verified_files"]==s.counts["file_requests"]
                    print(json.dumps(dict(n=n,arm=label,bad=faults,observed=observed,counts=s.counts,trace=s.trace)))
                    if faults==9: continue
                    counts.setdefault(label,[]).append((s.counts["syntax"],s.counts["file_requests"]))
            for label,pairs in counts.items():
                print("summary",n,label,len(pairs),"targets/files",min(pairs),max(pairs),
                      "sum",tuple(map(sum,zip(*pairs))))
        abstentions=[]
        def refuse(name, action):
            try:
                action()
            except Refused as exc:
                abstentions.append(name)
                print("refused",name,str(exc).splitlines()[0][:100])
            else:
                raise AssertionError(name)
        a,b = proposals[0,0],proposals[3,0]
        both = range(4)
        refuse("conflict",lambda:session([a,b],both).probe(3))
        refuse("duplicate",lambda:session([a,a],both))
        refuse("missing",lambda:session([(a[0],"no-such-proposal.py")],[0,1]))
        other = proposals[1,0]
        changed = (make("rewrite",{a[1]:"z = 0\n",other[1]:"z = 1\n"},a[0]),other[1])
        refuse("rewrite",lambda:session([a,changed],both).probe(3))
        assert len(abstentions)==4
        print("subprocesses",commands.total(),commands,"setup",setup,"refusals",abstentions)


if __name__=="__main__":
    main()
