"""One erasure when a switch is guaranteed."""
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
        compile_unit("GuaranteedOptimum")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def run(where,build=True):
    with tempfile.TemporaryDirectory(prefix="batch-history-") as folder:
        root,a,c=extracted(Path(folder))
    src="""
import GuaranteedOptimum
open Envelope Envelope.FixedLoss
#eval do
  for m in List.range 9 do
    for i in List.range' 1 m do
      for j in List.range' i (m-i+1) do
        let q := Target.test m i j
        IO.println q.2
        IO.println (q.1.parents (Pool.top m))
    IO.println ((Guaranteed.questions m).map fun (p : Nat × Nat) => [p.1,p.2])
"""
    lines=iter(execute(src,where,build))
    suites=checks=0
    for m in range(9):
        states=range(1,m+1)
        tests={}
        for i in states:
            for j in range(i,m+1):
                word,parents=[json.loads(next(lines)) for _ in range(2)]
                tests[i,j]={a:observe(child(rows(m,True,a),4*(m+3),parents),word)[1:] for a in states}
        chosen=[tuple(sorted(p)) for p in json.loads(next(lines))]
        assert len(chosen)==(0 if m<2 else (2*m+2)//3)
        for e in range(-1,len(chosen)):
            assert len({tuple(tests[q][a] for j,q in enumerate(chosen) if j!=e) for a in states})==m
            checks+=1
        if m<=5:
            for n in range(len(chosen)):
                for suite in combinations_with_replacement(tests,n):
                    suites+=1
                    assert any(sum(tests[q][i]!=tests[q][j] for q in suite)<2
                               for i,j in combinations(states,2))
    assert suites+checks<=10000 and not list(lines)
    print(suites,"shorter lists excluded m<=5,",checks,"construction controls m<=8")
    t={a:{a:0,root:1},c:{c:0,a:1,root:2}}
    replies=[observe(t,[a,c]),None,observe(t,[a,c])]
    assert replies[0]==replies[2]==([c],a,None) and replies[1] is None
    print("external failure distinct from absent maximal answer passed")


if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="fixed-check-") as folder:
        run(Path(folder))
