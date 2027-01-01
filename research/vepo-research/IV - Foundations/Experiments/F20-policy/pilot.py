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

from policy import execute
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
            if commands.total() > 260:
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
    with tempfile.TemporaryDirectory(prefix="f20-") as temp:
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
        for i in range(6):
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
        legal = [m for m in range(64) if not (m & 7 and m & 56)]
        totals = Counter()
        for faults, cap, sparse in ([(f,3,True) for f in [0,1,2,4,8,16,32]] +
                                    [(9,3,True),(9,3,False),(3,2,True)]):
            s = session([proposals[i,(faults >> i)&1] for i in range(6)],legal)
            try:
                answer = execute(s,cap,[1]*7,one_fault=sparse)
            except Refused as exc:
                assert faults==3 and str(exc)=="observed multiple faults"
                print("visible",str(exc),s.trace)
                continue
            calls = sum(s.counts[k] for k in ("read","syntax","compose","op"))
            assert s.counts["bound_targets"] == s.counts["syntax"] <= cap
            assert s.counts["verified_files"] == s.counts["file_requests"] == answer.observed.bit_count()
            assert answer.observed ^ answer.inferred_clean == 63
            assert answer.faulty == (faults & answer.observed)
            if faults==9 and sparse:
                assert answer.faulty == 1 and answer.inferred_clean & 8
            else:
                assert answer.faulty==faults
            if faults.bit_count() <= 1:
                totals.update(s.counts)
                totals["calls"] += calls
            print(json.dumps(dict(faults=faults,cap=cap,sparse=sparse,calls=calls,
                             counts=s.counts,trace=s.trace,seen=answer.observed,
                             inferred=answer.inferred_clean,found=answer.faulty)))
        assert totals["calls"]==107
        print("summary",totals)
        print("subprocesses",commands.total(),commands,"setup",setup)


if __name__=="__main__":
    main()

