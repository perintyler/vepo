"""Compare schedule dependence with direct rank on all small mask families."""
import json
from itertools import product
from pathlib import Path
import os
import re
import subprocess
import tempfile
from cut_price_control import rank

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
        compile_unit("ScheduleLaw")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def audit(groups,allowed):
    m=len(groups)
    n=len(groups[0][0])
    rows=[]
    for s in allowed:
        for x in range(n):
            rows.append(tuple(t[x] if b else -1 for b,g in zip(s,groups,strict=True) for t in g))
    linear=rank([[int(a==v) for a in r for v in (-1,0,1)] for r in rows])
    upper=1+sum(rank([[1]+[t[x] for t in g] for x in range(n)]) for g in groups)
    rich=rank([[1,*s] for s in allowed])==m+1
    assert linear<=upper and (linear==upper)==rich
    return (len(set(rows)),linear,upper)

def run(where,build=True):
    total=0
    strict=0
    for m in range(1,4):
        masks=list(product(range(2),repeat=m))
        for code in range(1<<len(masks)):
            s=[t for i,t in enumerate(masks) if code>>i&1]
            zero=(0,0,0)
            t=(0,0,1)
            u=(0,1,1)
            for groups in [[[zero]]*m,[[t]]*m,[[t,u,t]]*m,[[zero,t],[u],[t,u]][:m]]:
                _,r,b=audit(groups,s)
                strict+=r<b
                total+=1
    assert total==1104
    x=list(product(range(2),repeat=2))
    ts=[tuple(int((h or not j) and not (u and v)) for h,u in x) for j,v in x]
    sep=[[t] for t in ts]
    a=audit(sep,list(product(range(2),repeat=4)))
    b=audit([ts],[(0,),(1,)])
    c=audit(sep,[(0,)*4,(1,)*4])
    assert a==(42,8,8) and b==(5,5,5) and c==(5,5,8)
    assert audit([[t],[t]],[(0,0),(1,0),(1,1)])[1:]==(5,5)
    src="""import ScheduleLaw
open Shared.Schedule
#eval do
  for s in [false,true] do
    for x in [false,true] do
      let o := answer (fun b => b) (fun b => b) (x,s)
      IO.println (match o with | none => 2 | some b => b.toNat)
"""
    assert list(map(int,execute(src,where,build)))==[2,2,0,1]
    print("schedule tables",total,"strict savings",strict,"independent",a,"global",b,"linked",c)

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="schedule-") as folder:
        run(Path(folder))
