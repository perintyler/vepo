"""Independent finite optimization on all pairs of small binary output maps."""
from pathlib import Path
from itertools import product
import os
import re
import json
import tempfile
import subprocess
from history_control import extracted,best
from pool_control import child,rows
from double_control import observe
from target_control import solve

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
        compile_unit("DirectSparse")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def run(where,build=True):
    with tempfile.TemporaryDirectory(prefix="sum-history-") as folder:
        root,a,c=extracted(Path(folder))
    src="""
import DirectSparse
open Envelope Envelope.Target
#eval do
  for m in List.range' 1 3 do
    for i in List.range' 1 m do
      for j in List.range' i (m-i+1) do
        let q := Target.test m i j
        IO.println q.2
        IO.println (q.1.parents (Pool.top m))
"""
    lines=iter(execute(src,where,build))
    checked=worldcount=0
    for m in range(1,4):
        N=m+3
        models=[rows(m,True,i) for i in range(m+1)]
        pairs=[]
        for i in range(1,m+1):
            for j in range(i,m+1):
                w,parents=[json.loads(next(lines)) for _ in range(2)]
                pairs.append([observe(child(t,4*N,parents),w)[1:] for t in models])
        maps=list(product([0,1],repeat=m+1))
        for F,G in product(maps,repeat=2):
            price=sum((sum(v!=H[0] for v in H)+1)//2 for H in (F,G))
            worlds=list(product(range(m+1),repeat=2))
            axis=[(0,0)]+[(i,0) for i,v in enumerate(F) if v!=F[0]]+[(0,i) for i,v in enumerate(G) if v!=G[0]]
            for states in [worlds,axis]:
                outputs=[(F[x],"error",G[y],F[x]) for x,y in states]
                checks=[[r[s[d]] for s in states] for d in [0,1] for r in pairs]
                assert solve(outputs,checks)==price
                checked+=1
                worldcount+=len(states)
        if m==1:
            assert solve([(i,"error",i,i) for i in range(2)],pairs)==1
            assert solve([(i,"error",j,i) for i,j in worlds],
                         [[r[s[d]] for s in worlds] for d in [0,1] for r in pairs])==2
    assert not list(lines) and worldcount<=10000
    print(checked,"direct sums",worldcount,"worlds, including sparse admissibility")
    t={a:{a:0,root:1},c:{c:0,a:1,root:2}}
    payload={a:best(t,[a,a]),c:best(t,[a,c])}
    assert [payload.get(x,"error") for x in [a,None,c,a]]==[(0,a),"error",(1,a),(0,a)]
    print("coupled one-query counterexample, supplied error and native chain passed")


if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="sum-check-") as folder:
        run(Path(folder))
