"""Test feasible individual blocks by conditioning exact occurrence counts."""
from fractions import Fraction
from itertools import combinations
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
        compile_unit("JointPairs")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def run(where,build=True):
    src="""import JointPairs
open Occupancy.Posterior.Combined
#eval do
  let rows := [[0,1,2],[0,0,1,2],[1,2],[],[0,0,1,1,2,2]]
  for a in rows do
    for b in rows do
      for d in [1,2,3,4,6] do
        let bs := blocks [a,b] id same d
        IO.println ((bs.map (fun s : List Nat => s.foldl (fun z i => z+2^i) 0)).mergeSort)
"""
    expected=[]
    rows=[[0,1,2],[0,0,1,2],[1,2],[],[0,0,1,1,2,2]]
    for a in rows:
        for b in rows:
            for d in [1,2,3,4,6]:
                us=sorted(set(a+b))
                def ok(s):
                    ratios=set()
                    for xs in a,b:
                        n=sum(x in s for x in xs)
                        if n:
                            ratios.add(tuple(Fraction(xs.count(x),n) for x in s))
                    return len(ratios)<=1 and all(d%p.denominator==0 for r in ratios for p in r)
                expected.append(str(sorted(sum(2**x for x in s) for i in range(len(us)+1)
                                           for s in combinations(us,i) if ok(s))))
    assert execute(src,where,build)==expected
    print("exact subset lists",len(expected),"including unequal masses")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="blocks-") as folder:
        run(Path(folder))
