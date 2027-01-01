"""Compare counted one-step decision with weighted explicit transcript unions."""
from collections import Counter
from itertools import combinations, product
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
        compile_unit("RefinedDiagonal")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def run(where,build=True):
    src="""import RefinedDiagonal
open Occupancy.Hall.Seed.Anonymous Occupancy.Hall.Seed.Powers
#eval do
  let samples := [[],[0],[0,0],[0,1],[1,0,1],[0,0,1]]
  for xs in samples do
    for ys in samples do
      for zs in samples do
        let pop := fun i : Nat => [xs,ys,zs][i]?.getD []
        for n in List.range 4 do
          IO.println (decideCounted [0,1,2] pop n)
  let r := fun i : Nat => if i=0 then [0,0,1] else [0,0,2]
  IO.println (test [0,1] r (fun x => if x=0 then 2 else 1) 1 3 4)
  IO.println (fast [0,1] (fun i => (r i).eraseDups) 1 3 4)
"""
    expected=[]
    for pop in product([[],[0],[0,0],[0,1],[1,0,1],[0,0,1]],repeat=3):
        for n in range(4):
            rows=[Counter(product([(x,xs.count(x)) for x in xs],repeat=n)) for xs in pop]
            def enough(js):
                union={}
                demand=0
                for row in js:
                    demand+=sum(row.values())
                    for word,k in row.items():
                        assert union.setdefault(word,k)==k
                return 2*demand<=3*sum(union.values())
            expected.append(all(enough(js) for k in range(4) for js in combinations(rows,k)))
    expected.extend([False,True])
    assert execute(src,where,build)==[str(b).lower() for b in expected]
    print("counted tests",len(expected)-2,"yes",sum(expected[:-2]),"deduplication flips decision")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="refined-") as folder:
        run(Path(folder))
