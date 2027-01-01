"""Check the full low-degree truth-table maxima and direct signed construction."""
from pathlib import Path
import os
import re
import json
import subprocess
import tempfile
from cut_price_control import rank
from influence_control import data,table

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
        compile_unit("QuadraticExact")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def value(x,y):
    u,v,s,t=[1-2*b for b in (x>>1,x&1,y>>1,y&1)]
    z=u*v+u*s+v*t-s*t
    assert abs(z)==2
    return int(z==2)

def run(where,build=True):
    best={}
    count=0
    for n in range(5):
        for t in range(1<<(1<<n)):
            v=table(n,t)
            d=data(n,v)[0]
            if d>2:
                continue
            count+=1
            for p in range(n+1):
                q=n-p
                r=rank([v[i:i+(1<<q)] for i in range(0,len(v),1<<q)])
                for bound in range(d,3):
                    k=(p,q,bound)
                    best[k]=max(best.get(k,0),r)
    assert len(best)==45
    assert all(r==1<<(min(p,q,2) if d==2 else 0) for (p,q,d),r in best.items())
    src="""import QuadraticExact
open Multilinear Influence Cut Quadratic
#eval do
  for x in cube 2 do
    IO.println ((cube 2).map (fun y => if gate (x++y)=1 then 1 else 0))
  for p in List.range 5 do
    for q in List.range 5 do
      IO.println ((List.range 3).map (cap p q))
"""
    lines=[json.loads(s) for s in execute(src,where,build)]
    w=[[value(i,j) for j in range(4)] for i in range(4)]
    assert lines[:4]==w and rank(w)==4 and data(4,sum(w,[]))==[2,4,16,4]
    assert lines[4:]==[[1,1,1<<min(p,q,2)] for p in range(5) for q in range(5)]
    assert rank([[1,1],[1,0]])==2 and rank([[0,0],[0,1]])==1
    print("degree at most two",count,"maxima",len(best),"gate",w,"Lean caps",75)

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="quadratic-") as folder:
        run(Path(folder))
