"""Check table scores including a failure of pattern sufficiency."""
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
        compile_unit("PatternCounter")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def run(where,build=True):
    src="""import PatternCounter
open Occupancy.Posterior Occupancy.Marginal.Stop.Many.Tables Occupancy.Hall.Seed
#eval do
  for f in [0,1,2] do
    IO.println (slow [false] flip (fun _ => 1) 1 f 4)
  let t := fun i => if i then (1:Int) else 0
  for u in plans cases (endpoint 0) (answers cases t) do
    for i in cases do
      IO.println (matrix flip t 1 1 4 i (u ∘ pattern cases (Powers.words flip 1)))
"""
    rows=execute(src,where,build)
    assert rows[:3]==["true"]*3
    pairs=list(zip(map(int,rows[3::2]),map(int,rows[4::2])))
    assert len(pairs)==16 and set(pairs)=={(-12,4),(4,-12)}
    assert all(a+b<0 for a,b in pairs)
    # An equal mixture achieves the weaker one-half failure cap, no pure rule can.
    assert all(min(a+4,b+4)<0 for a,b in pairs)
    assert all(sum(v+4 for v in z)==0 for z in zip(*set(pairs)))
    assert all(sum(x!=i for x in [i,i,i,not i])==1 for i in (True,False))
    print("3 singleton decisions, 16 two-case tables, mixed separation and prior obstruction")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="pat-") as folder:
        run(Path(folder))
