"""Exact check of cap and expected-cost mixtures, including zero error."""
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
        compile_unit("CapMarginal")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def run(where,build=True):
    trials=boundary=miss=events=0
    for t in range(1,6):
        for s in range(t+1):
            for n in range(6):
                for f,g in [(0,1),(1,3),(1,4),(4,9)]:
                    a=2*f*t**n-g*s**n
                    b=(g-2*f)*t**n
                    if a<0:
                        miss+=1
                        continue
                    assert b>0
                    boundary+=a==0
                    for side in (1,2):
                        loss=work=0
                        for l in product([0]*s+[side]*(t-s),repeat=n):
                            loss+=a
                            hit=next((i+1 for i,x in enumerate(l) if x),None)
                            if hit is None:
                                loss+=b
                            work+=2*b*(hit or n)
                            events+=1
                        vol=2*(a+b)*t**n
                        assert g*loss==f*vol
                        assert g*(t-s)*work==(g-2*f)*t*vol
                        trials+=1
    assert boundary and miss
    src="""import CapMarginal
open Occupancy.Marginal.Stop Occupancy.Marginal.Stop.Sharp
def tag (x : Nat) := if x=0 then none else some x
#eval do
  for n in [1,2,3] do
    let seeds := Cap.block 1 2 (2*3^n-3*2^n) (3^n)
    IO.println (work [0,0,1] seeds (Cap.play tag n) n)
    IO.println ((run (Cap.untilCap tag n 2) [] (List.replicate n 0)).1.getD 0)
"""
    assert list(map(int,execute(src,where,build)))==[v for n in (1,2,3)
          for v in [6*(3**n-2**n)*3**n,2]]
    print("mixtures",trials,"zero blind weights",boundary,"insufficient caps",miss,"transcripts",events)

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="capped-") as folder:
        run(Path(folder))
