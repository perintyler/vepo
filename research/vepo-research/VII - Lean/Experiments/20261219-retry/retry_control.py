"""Optimize adaptive erasure strategies on small labelled graph families."""
from pathlib import Path
from itertools import product
from collections import Counter
from functools import cache
import os
import re
import json
import tempfile
import subprocess
from history_control import extracted
from pool_control import child,rows
from double_control import observe



def solve(outputs,tests,e):
    @cache
    def cost(states,left):
        if len({outputs[i] for i in states})<=1:
            return 0
        vals=[]
        for t in tests:
            classes={}
            for i in states:
                classes.setdefault(t[i],[]).append(i)
            if len(classes)>1:
                branches=[cost(tuple(s),left) for s in classes.values()]
                if left:
                    branches.append(cost(states,left-1))
                vals.append(1+max(branches))
        return min(vals)
    return cost(tuple(range(len(outputs))),e)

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
        compile_unit("RetryPrice")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def run(where,build=True):
    with tempfile.TemporaryDirectory(prefix="promise-history-") as folder:
        root,a,c=extracted(Path(folder))
    src="""
import RetryPrice
open Envelope
#eval do
  for m in List.range' 1 4 do
    for i in List.range' 1 m do
      for j in List.range' i (m-i+1) do
        let q := Target.test m i j
        IO.println q.2
        IO.println (q.1.parents (Pool.top m))
"""
    lines=iter(execute(src,where,build))
    total=0
    for m in range(5):
        t=[rows(m,True,i) for i in range(m+1)]
        menu=[]
        for i in range(1,m+1):
            for j in range(i,m+1):
                word,parents=[json.loads(next(lines)) for _ in range(2)]
                outcomes=[observe(child(g,4*(m+3),parents),word) for g in t]
                menu.append([(tuple(xs),b,d) for xs,b,d in outcomes])
        for mask in range(2**(m+1)):
            legal=[i for i in range(m+1) if mask>>i&1]
            tests=[[r[i] for i in legal] for r in menu]
            for F in product(range(2),repeat=m+1):
                out=[F[i] for i in legal]
                counts=Counter(out)
                keep=counts[F[0]] if 0 in legal else max(counts.values(),default=0)
                expected=(len(legal)-keep+1)//2
                for e in [0,1,2,3]:
                    assert solve(out,tests,e)==(expected+e if expected else 0)
                    total+=1
    assert not list(lines) and total<=10000
    print(total,"binary promise tasks with adaptive erasures e=0..3")
    t={a:{a:0,root:1},c:{c:0,a:1,root:2}}
    assert observe(t,[a,c])==([c],a,None)
    assert solve([],[],3)==solve([a,a],[],3)==0
    print("ordered chain, empty and constant controls passed")


if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="promise-check-") as folder:
        run(Path(folder))
