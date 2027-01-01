"""Minimize occupied labels by enumeration, then contrast full and restricted workloads."""
from itertools import product
from pathlib import Path
import os
import re
import subprocess
import tempfile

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
        compile_unit("DoublePrice")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def run(where,build=True):
    src="""import DoublePrice
open Occupancy.Posterior.Combined Occupancy.Posterior.Combined.Double
#eval do
  let rows := [[],[0,1,2],[0,1,2,3,4],[0,0,1,2],[1,1,2,2],[2,1,0]]
  for a in rows do
    for b in rows do
      for k in [0,1] do
        let c := fun x : Nat => x*k%2
        let p := paired [a,b] id c
        IO.println (optimum [a,b] id c)
        IO.println (((a++b).map p).eraseDups.length)
  IO.println (([0,2].map (paired [()] triple same)).eraseDups.length)
  IO.println (([0,2].map (merge [0,2])).eraseDups.length)
  IO.println (Occupancy.Posterior.Restore.feasible [()] triple (merge [0,2]) 2)
"""
    rows=[[],[0,1,2],[0,1,2,3,4],[0,0,1,2],[1,1,2,2],[2,1,0]]
    expected=[]
    total=0
    for a,b,k in product(rows,rows,range(2)):
        us=sorted(set(a+b))
        m=len(us)
        for f in product(range(m),repeat=m):
            total+=1
            g=dict(zip(us,f))
            if len(set(f))>=m:
                continue
            ok=True
            for z in set(f):
                s=[x for x in us if g[x]==z]
                ok &= len(s)<=2 and len({(x*k%2,a.count(x),b.count(x)) for x in s})<=1
            if ok:
                m=len(set(f))
        expected.extend([str(m)]*2)
    assert execute(src,where,build)==expected+["2","1","true"]
    print(len(expected)//2,"minima",total,"assignments, restricted workload 2 versus 1")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="double-price-") as folder:
        run(Path(folder))
