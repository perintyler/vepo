"""Check shared lists for singleton outputs by independent multiset enumeration."""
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
        compile_unit("CommonSeparation")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def run(where,build=True):
    with tempfile.TemporaryDirectory(prefix="batch-history-") as folder:
        root,a,c=extracted(Path(folder))
    src="""
import CommonSeparation
open Envelope Envelope.FixedLoss
#eval do
  for m in List.range 6 do
    for i in List.range' 1 m do
      for j in List.range' i (m-i+1) do
        let q := Target.test m i j
        IO.println q.2
        IO.println (q.1.parents (Pool.top m))
    IO.println (Guaranteed.cost m)
    IO.println (Histogram.cost (Histogram.outputs m CommonList.mark))
"""
    lines=iter(execute(src,where,build))
    suites=0
    for m in range(6):
        states=range(1,m+1)
        tests={}
        for i in states:
            for j in range(i,m+1):
                word,parents=[json.loads(next(lines)) for _ in range(2)]
                tests[i,j]={a:observe(child(rows(m,True,a),4*(m+3),parents),word)[1:] for a in states}
        total,individual=(int(next(lines)),int(next(lines)))
        first={}
        common=None
        for n in range(total+1):
            for suite in combinations_with_replacement(tests,n):
                suites+=1
                unresolved=set()
                for i,j in combinations(states,2):
                    if sum(tests[q][i]!=tests[q][j] for q in suite)<2:
                        unresolved.update([i,j])
                for s in states:
                    if s not in unresolved:
                        first.setdefault(s,n)
                if not unresolved:
                    common=n
                    break
            if common is not None:
                break
        assert common==total and all(first[s]==individual for s in states)
        if m>1:
            assert individual==2 and (total>2)==(m>=4)
            assert len({int(s==1) for s in states})==2
    assert suites<10000 and not list(lines)
    print(suites,"shared-list multisets through five labels")
    t={a:{a:0,root:1},c:{c:0,a:1,root:2}}
    replies=[observe(t,[a,c]),None,observe(t,[a,c])]
    assert replies[0]==replies[2]==([c],a,None) and replies[1] is None
    print("external failure distinct from absent maximal answer passed")


if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="fixed-check-") as folder:
        run(Path(folder))
