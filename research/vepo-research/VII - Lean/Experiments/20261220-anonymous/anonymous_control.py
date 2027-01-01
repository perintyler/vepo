"""Anonymous simulation multiplicities and denominator controls."""
from collections import Counter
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
        compile_unit("AnonymousCounted")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def run(where,build=True):
    src="""import AnonymousCounted
open Occupancy Occupancy.Batch Occupancy.Hall.Seed.Anonymous
open Occupancy.Marginal.Stop.Sharp
#eval do
  let xs := [[0,0,0,1,1],[0,0,0,2,3]]
  IO.println (scale xs id)
  IO.println (scale ([] : List (List Nat)) id)
  for x in [1,2,3,4] do
    for z in List.range 36 do
      IO.println (simulate id 12 3 999 (fun y t => 3*y.2+t) x z)
  for n in List.range 4 do
    for l in xs do
      let w := draws (counted l) n
      IO.println (labeled (weight Prod.snd) w).length
"""
    rows=list(map(int,execute(src,where,build)))
    assert rows[:2]==[6,1]
    for i in range(4):
        y=rows[2+36*i:2+36*(i+1)]
        assert Counter(y)=={z:12//(i+1) for z in range(3*(i+1))}
        assert y!=[z%3 for z in range(36)] or i==0
    assert rows[146:]==[5**n for n in range(4) for _ in range(2)]
    print("144 simulated responses, 8 transcript counts, LCM 6 and 1")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="anonymous-") as folder:
        run(Path(folder))
