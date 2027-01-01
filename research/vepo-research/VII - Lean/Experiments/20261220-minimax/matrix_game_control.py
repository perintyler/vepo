"""Verify a small matrix alternative independently of elimination."""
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
        compile_unit("GameLaw")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def run(where,build=True):
    src="""import GameLaw
open Occupancy.Game
def m (w i j : Nat) := ((w / 3^(2*i+j) % 3 : Nat) : Int)-1
#eval do
  for w in List.range 81 do
    IO.println (decideGame [0,1] [0,1] (m w))
  IO.println (decideGame [] [1] (m 0))
  IO.println (decideGame [] [] (m 0))
  IO.println (decideGame [0] [] (m 0))
"""
    controls=[]
    opts=list(product(range(4),repeat=2))[1:]
    mixes=0
    for w in range(81):
        a=[[w//(3**(2*i+j))%3-1 for j in range(2)] for i in range(2)]
        hit=any(all(sum(x*y for x,y in zip(row,p))>=0 for row in a) for p in opts)
        reject=any(all(sum(x*y for x,y in zip(col,p))<0 for col in zip(*a)) for p in opts)
        assert hit!=reject
        mixes+=hit and not any(min(col)>=0 for col in zip(*a))
        controls.append(str(hit).lower())
    assert execute(src,where,build)==controls+["true","false","false"]
    print("games",81,"require mixing",mixes,"empty controls",3)

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="payoff-") as folder:
        run(Path(folder))
