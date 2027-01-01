"""Independent common-event counts and executable fair fallback."""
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
        compile_unit("PairFixed")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def run(where,build=True):
    src="""import PairFixed
open Occupancy.Marginal.Stop.Sharp
def tag (x : Nat) := if x=0 then none else some x
#eval do
  for s in List.range 2 do
    for v in List.range 27 do
      let xs := (List.range 3).map (fun i => (v/3^i)%3)
      IO.println (fallback tag xs (s+1))
"""
    expected=[]
    for seed in [1,2]:
        for v in range(27):
            l=[(v//3**i)%3 for i in range(3)]
            expected.append(str(next((x for x in l if x),seed)))
    assert execute(src,where,build)==expected
    exact=events=0
    for t in range(1,6):
        for s in range(t+1):
            for n in range(6):
                for side in (1,2):
                    population=[0]*s+[side]*(t-s)
                    failures=0
                    for l in product(population,repeat=n):
                        for seed in (1,2):
                            guess=next((x for x in l if x),seed)
                            failures+=guess!=side
                            events+=1
                    assert failures==s**n
                    assert (3*failures<=2*t**n)==(3*s**n<=2*t**n)
                    exact+=3*s**n==2*t**n
    assert exact>0
    print("seeded samples",events,"inclusive equalities",exact)

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="pairfixed-") as folder:
        run(Path(folder))
