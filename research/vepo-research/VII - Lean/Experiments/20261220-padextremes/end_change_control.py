"""Check all three by three deficit relations for one word."""
from itertools import product
from pathlib import Path
import os
import re
import json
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
        compile_unit("EndCancel")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()





from itertools import combinations
from functools import lru_cache



def run(where,build=True):
    src="""import EndCancel
open EndTrim
def fit (m a b : Nat) : Int :=
  if (List.range (a+1)).any (fun i => (List.range (b+1)).any
    (fun j => m.testBit (3*i+j))) then 1 else 0
#eval do
  for m in List.range 512 do
    IO.println (fit m 1 2 + fit m 2 1 - fit m 2 2 - fit m 1 1)
"""
    got=list(map(int,execute(src,where,build)))
    result=[]
    corner=extra=both=joint=0
    for mask in range(512):
        pairs={divmod(i,3) for i in range(9) if mask>>i&1}
        trim={i for i,j in pairs if i<2} and {j for i,j in pairs if j<2}
        if pairs=={(2,2)}:
            corner+=1
            result.append(-1)
        elif trim and all(max(x,y)==2 for x,y in pairs):
            if {(2,0),(0,2)}<=pairs:
                both+=1
            else:
                extra+=1
            result.append(1)
        else:
            joint+=bool(trim)
            result.append(0)
        if all(i+j<=2 for i,j in pairs):
            assert result[-1]==int({(2,0),(0,2)}<=pairs and not any(max(p)<2 for p in pairs))
    assert got==result and min(corner,extra,both,joint)>0
    print("512 relations, corners, extra crossings, both extremes, joint",corner,extra,both,joint)

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="trim-change-") as folder:
        run(Path(folder))
