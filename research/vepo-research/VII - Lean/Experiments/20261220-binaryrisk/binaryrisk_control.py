"""Bounded misclassification penalties versus the universal risk test."""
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
        compile_unit("PosteriorBinary")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def run(where,build=True):
    src="""import PosteriorBinary
#eval do
  let pop := fun i : Nat => (List.replicate (i%4) 0)++(List.replicate (i/4) 1)
  for i in List.range 16 do
    for j in List.range 16 do
      IO.println (Occupancy.Posterior.test [i,j] pop (fun _ => 0))
"""
    expected=[]
    for i,j in product(range(16),repeat=2):
        u,v=(i%4,i//4),(j%4,j//4)
        def safe(a,b):
            return min(a*sum(u),b*sum(v))==sum(min(a*x,b*y) for x,y in zip(u,v))
        possible=all(safe(a,b) for a in range(1,1+sum(v)) for b in range(1,1+sum(u)))
        assert possible==safe(sum(v),sum(u))
        expected.append(possible)
    assert execute(src,where,build)==[str(x).lower() for x in expected]
    print("bounded penalty checks",len(expected),"strict witnesses",expected.count(False))

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="binaryrisk-") as folder:
        run(Path(folder))
