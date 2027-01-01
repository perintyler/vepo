"""Compare component partition and feasibility against every small labeled partition."""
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
        compile_unit("JointBuild")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def run(where,build=True):
    src="""import JointBuild
open Occupancy.Posterior.Combined
#eval do
  for l in [[],[0],[0,1,2],[0,0,1,2],[0,1,2,3],[0,0,1,1,2],[1,2,3]] do
    for d in [1,2,3,4,5,6] do
      for k in [0,1] do
        let c := fun x : Nat => x*k%2
        IO.println (testKey [l] id c d)
        let g := buildKey [l] id c d
        for x in l do
          for y in l do
            let f := buildKey [List.reverse l] id c d
            IO.println (decide (g x=g y))
            IO.println (decide (f x=f y))
"""
    expected=[]
    for l in [[],[0],[0,1,2],[0,0,1,2],[0,1,2,3],[0,0,1,1,2],[1,2,3]]:
        us=sorted(set(l))
        for d,k in product(range(1,7),range(2)):
            maps=[]
            for lab in product(us,repeat=len(us)):
                g=dict(zip(us,lab))
                if all(d*l.count(x)%sum(g[x]==g[y] for y in l)==0 and
                       all(g[x]!=g[y] or k*x%2==k*y%2 for y in us) for x in us):
                    maps.append(g)
            r={(x,y) for g in maps for x in us for y in us if g[x]==g[y]}
            for z in us:
                r |= {(x,y) for x in us for y in us if (x,z) in r and (z,y) in r}
            expected.append(any(all(g[x]==g[y] for x,y in r) for g in maps))
            expected.extend((x,y) in r for x in l for y in l for _ in range(2))
    assert execute(src,where,build)==[str(x).lower() for x in expected]
    print("84 partitions and decisions",len(expected),"entries")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="components-") as folder:
        run(Path(folder))
