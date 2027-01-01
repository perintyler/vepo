"""Score all small pattern tables, keeping duplicates and intersections."""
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
        compile_unit("PatternDecision")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def run(where,build=True):
    src="""import PatternDecision
open Occupancy.Posterior Occupancy.Marginal.Stop.Many.Tables
#eval do
  let is := [0,1,2]
  let obs := fun i : Nat => [[0,0,1],[0,1,1,2],[]][i]?.getD []
  for n in List.range 5 do
    for i in is do
      for m in List.range 8 do
        IO.println (tally obs n is (obs i) (fun s =>
          if s.foldl (fun z j => z+2^j) 0=m then 1 else 0))
  for n in [0,1,1000] do
    IO.println (Occupancy.Posterior.run [0] obs (fun _ => 1) n 1 3)
  let pop := fun i : Nat => [[0,0,1],[0,0,2]][i]?.getD []
  let t := fun i : Nat => if i=0 then (3:Int) else 5
  for u in plans [0,1] (endpoint 0) (answers [0,1] t) do
    for i in [0,1] do
      IO.println (compiled [0,1] pop t 1 0 3 i u)
"""
    rows=execute(src,where,build)
    xs=[[0,0,1],[0,1,1,2],[]]
    ref=[]
    for n in range(5):
        for l in xs:
            counts=[0]*8
            for w in product(l,repeat=n):
                counts[sum(2**i for i,x in enumerate(xs) if set(w)<=set(x))]+=1
            ref.extend(counts)
    assert list(map(int,rows[:120]))==ref
    assert rows[120:123]==["true"]*3
    scores=list(zip(map(int,rows[123::2]),map(int,rows[124::2])))
    assert len(scores)==81 and (0,0) in scores and (-9,-9) in scores
    print("120 pattern counts, 3 decisions through n=1000, 81 touching-interval tables")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="tally-") as folder:
        run(Path(folder))
