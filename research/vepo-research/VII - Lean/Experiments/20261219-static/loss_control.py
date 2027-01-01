"""Compare Lean fixed batches with exhaustive minimum-distance menus."""
from pathlib import Path
from itertools import product,combinations_with_replacement,combinations
import os
import re
import json
import tempfile
import subprocess
from history_control import extracted
from pool_control import child,rows
from double_control import observe

def execute(source,where,build=True):
    lean=Path.home()/"repos/vepo-research/VII - Lean/lean"
    env=dict(os.environ,LEAN_PATH=str(where))
    if build:
        proof=Path(__file__).resolve().parent/"Proofs"
        done={"Std"}
        def compile_unit(name):
            if name in done:
                return
            p=proof/(name+".lean")
            for dep in re.findall(r"^import (\w+)$",p.read_text(),re.M):
                compile_unit(dep)
            subprocess.run([lean,"-R",proof,"-o",where/(name+".olean"),p],
                           env=env,check=True,stdout=subprocess.DEVNULL)
            done.add(name)
        compile_unit("LossOptimum")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def run(where,build=True):
    with tempfile.TemporaryDirectory(prefix="batch-history-") as folder:
        root,a,c=extracted(Path(folder))
    src="""
import LossOptimum
open Envelope Envelope.FixedLoss
#eval do
  for m in List.range 4 do
    for i in List.range' 1 m do
      for j in List.range' i (m-i+1) do
        let q := Target.test m i j
        IO.println q.2
        IO.println (q.1.parents (Pool.top m))
    for mask in List.range (2^m) do
      let w := (List.range' 1 m).filter fun i => (mask / 2^(i-1)) % 2 == 1
      for f in List.range' 1 3 do
        IO.println ((FixedLoss.batch f w).map fun (p : Nat × Nat) => [p.1,p.2])
"""
    lines=iter(execute(src,where,build))
    tables=suites=controls=0
    for m in range(4):
        states=range(m+1)
        tests={}
        for i in range(1,m+1):
            for j in range(i,m+1):
                word,parents=[json.loads(next(lines)) for _ in range(2)]
                tests[i,j]=[observe(child(rows(m,True,a),4*(m+3),parents),word) for a in states]
        masks={}
        for mask in range(2**m):
            for f in range(1,4):
                masks[mask,f]=[tuple(sorted(p)) for p in json.loads(next(lines))]
        pairs=list(combinations(states,2))
        targets=list(product(range(3),repeat=m+1))
        for f in range(1,4):
            pending=set(targets)
            for n in range(6):
                for suite in combinations_with_replacement(tests,n):
                    suites+=1
                    close={(i,j) for i,j in pairs if sum(tests[q][i]!=tests[q][j] for q in suite)<f}
                    for F in list(pending):
                        if any(F[i]!=F[j] for i,j in close):
                            continue
                        mask=sum(1<<(i-1) for i in range(1,m+1) if F[i]!=F[0])
                        chosen=masks[mask,f]
                        assert len(chosen)==n
                        for erased in combinations(range(n),min(f-1,n)):
                            dec={}
                            for a in states:
                                transcript=tuple((tuple(tests[q][a][0]),*tests[q][a][1:])
                                    for k,q in enumerate(chosen) if k not in erased)
                                assert dec.setdefault(transcript,F[a])==F[a]
                            controls+=1
                        pending.remove(F)
                        tables+=1
                if not pending:
                    break
            assert not pending
    assert not list(lines) and suites+tables+controls<=10000
    print(tables,"ternary fixed tasks,",suites,"multisets,",controls,"erasure masks")
    t={a:{a:0,root:1},c:{c:0,a:1,root:2}}
    replies=[observe(t,[a,c]),None,observe(t,[a,c])]
    assert replies[0]==replies[2]==([c],a,None) and replies[1] is None
    print("external failure distinct from absent maximal answer passed")


if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="fixed-check-") as folder:
        run(Path(folder))
