"""Small exact tests of finite estimator feasibility."""
from pathlib import Path
from fractions import Fraction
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
        compile_unit("PolicyMarginal")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def run(where,build=True):
    # Under A the only raw symbol is zero. Under B one of T positions
    # is one. All available error on A may be spent guessing B on zero.
    src="""import PolicyMarginal
open Occupancy.Marginal.Stop.Many.Tables
def cases (k : Nat) (i : Bool) := List.replicate k 0 ++ [if i then 1 else 0]
#eval do
  for k in List.range 6 do
    IO.println (raw [false,true] (cases k) 1 1)
  IO.println (indexed [false,true] (cases 1) 1 1)
  IO.println (raw [false,true] (cases 1) 1 0)
  for a in [5,6] do
    IO.println (check [3,a] (fun _ => [0]) (fun t => (t:Int)) 0 0 1)
  for k in [2,3,4] do
    IO.println (check [0,1,2] (fun _ => [0]) (fun t => (t:Int)) 0 2 k)
"""
    rows=execute(src,where,build)
    expected=[Fraction(k,k+1)*Fraction(2,3)<=Fraction(1,3) for k in range(6)]
    expected += [True,False,True,False,True,True,False]
    assert rows==[str(v).lower() for v in expected],rows
    print("estimator decisions",len(rows),"yes",sum(expected),"no",len(rows)-sum(expected))

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="estimators-") as folder:
        run(Path(folder))
