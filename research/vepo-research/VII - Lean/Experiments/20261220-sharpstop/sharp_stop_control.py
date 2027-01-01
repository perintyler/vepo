"""Check both geometric identities for the three-outcome seeded rule."""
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
        compile_unit("SharpLaw")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def run(where,build=True):
    cases=events=0
    for t in range(1,6):
        for r in range(t+1):
            for n in range(6):
                pop=t**n
                s=t-r
                for side in (1,2):
                    hits=work=0
                    for l in product([0]*s+[side]*r,repeat=n):
                        for seed in [1,2,0]:
                            y=seed
                            if not seed:
                                for x in l:
                                    work+=1
                                    if x:
                                        y=x
                                        break
                            hits+=int(y==side)
                            events+=1
                    assert hits==2*pop-s**n
                    assert r*work==t*(pop-s**n)
                    if r==0:
                        assert work==n*pop and hits==pop
                    cases+=1
    src="""import SharpLaw
open Occupancy.Marginal.Stop Occupancy.Marginal.Stop.Sharp
def tag (x : Nat) := if x=0 then none else some x
#eval do
  for n in List.range 6 do
    IO.println (work [0,0,1] (mix 1 2) (plan tag) n)
"""
    assert list(map(int,execute(src,where,build)))==[3*(3**n-2**n) for n in range(6)]
    print("exact mixtures",cases,"seeded transcripts",events)

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="sharpstop-") as folder:
        run(Path(folder))
