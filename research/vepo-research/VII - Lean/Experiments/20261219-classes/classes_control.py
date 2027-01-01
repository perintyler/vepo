"""Solve grouped one-erasure tasks by independent multiset enumeration."""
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
        compile_unit("ClassOptimum")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def run(where,build=True):
    with tempfile.TemporaryDirectory(prefix="batch-history-") as folder:
        root,a,c=extracted(Path(folder))
    src="""
import ClassOptimum
open Envelope Envelope.FixedLoss
#eval do
  for m in List.range 7 do
    for i in List.range' 1 m do
      for j in List.range' i (m-i+1) do
        let q := Target.test m i j
        IO.println q.2
        IO.println (q.1.parents (Pool.top m))
    for p in List.range (m/2+1) do
      IO.println (Classes.packed m p)
    for r in List.range (m+1) do
      IO.println (need r 2)
"""
    lines=iter(execute(src,where,build))
    suites=checked=prefer_skip=prefer_pair=0
    for m in range(7):
        states=range(1,m+1)
        tests={}
        for i in states:
            for j in range(i,m+1):
                word,parents=[json.loads(next(lines)) for _ in range(2)]
                tests[i,j]={a:observe(child(rows(m,True,a),4*(m+3),parents),word)[1:] for a in states}
        packed=[int(next(lines)) for p in range(m//2+1)]
        skip=[int(next(lines)) for r in range(m+1)]
        pending={tuple(states)}
        if m<=5:
            pending.update(product(range(3),repeat=m))
        for n in range(5):
            choices=combinations_with_replacement(tests,n)
            if m==6 and n==4:
                choices=[((1,2),(1,3),(4,5),(4,6))]
            for suite in choices:
                suites+=1
                close=[(i,j) for i,j in combinations(states,2)
                       if sum(tests[q][i]!=tests[q][j] for q in suite)<2]
                for F in list(pending):
                    if any(F[i-1]!=F[j-1] for i,j in close):
                        continue
                    sizes=[F.count(x) for x in set(F)]
                    a1=packed[sum(y//2 for y in sizes)]
                    a2=skip[m-max(sizes,default=0)]
                    assert min(a1,a2)==n
                    prefer_skip+=a2<a1
                    prefer_pair+=a1<a2
                    checked+=1
                    pending.remove(F)
            if not pending:
                break
        assert not pending
    assert checked+suites<=10000 and not list(lines) and prefer_pair and prefer_skip
    print(checked,"grouped tasks",suites,"multisets",prefer_skip,"prefer skipping",prefer_pair,"prefer packing")
    t={a:{a:0,root:1},c:{c:0,a:1,root:2}}
    replies=[observe(t,[a,c]),None,observe(t,[a,c])]
    assert replies[0]==replies[2]==([c],a,None) and replies[1] is None
    print("external failure distinct from absent maximal answer passed")


if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="fixed-check-") as folder:
        run(Path(folder))
