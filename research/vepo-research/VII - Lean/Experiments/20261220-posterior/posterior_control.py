"""Compare optimal prior risks with and without support compression."""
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
        compile_unit("PosteriorPrior")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def run(where,build=True):
    src="""import PosteriorPrior
open Occupancy.Posterior Occupancy.Hall.Seed
#eval do
  for m in List.range 64 do
    let obs := fun i : Nat => [0,0,1].filter (fun x => Nat.testBit m (2*i+x))
    for x in [0,1] do
      IO.println (pattern [0,1,2] obs x)
"""
    lines=iter(execute(src,where,build))
    n=0
    for m in range(64):
        rows=[[x for x in [0,0,1] if m>>(2*i+x)&1] for i in range(3)]
        keys=[tuple(i for i,r in enumerate(rows) if x in r) for x in [0,1]]
        for k in keys:
            assert next(lines)==str(list(k))
        for l in product(range(3),repeat=3):
            def loss(t):
                return sum(l[i]*sum(t[x]!=i and t[x]!=i+1 for x in xs)
                           for i,xs in enumerate(rows))
            scores=[(loss(t),t) for t in product(range(4),repeat=2)]
            assert min(scores)[0]==min(v for v,t in scores if keys[0]!=keys[1] or t[0]==t[1])
            n+=1
    assert list(lines)==[]
    print("integer prior and overlapping answer controls",n)

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="prior-") as folder:
        run(Path(folder))
