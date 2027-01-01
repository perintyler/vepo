"""Recompute exact overlaps of the left and right guard masks."""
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
        compile_unit("TagMasks")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()





from itertools import combinations
from functools import lru_cache




def supports(p,q):
    sets=[]
    for a,b in product(range(2),repeat=2):
        text=[0]*(2-a)+[0,1]*p+[0]*(2-b)+[0,1]*q+[0]*(a+b)
        sets.append({i for i,c in enumerate(text) if c})
    return sets

def run(where,build=True):
    src="""import TagMasks
open EndTrim EndTrim.Tags
#eval do
  for p in List.range 7 do
    for q in List.range 7 do
      for i in List.range 4 do
        let a := front p q (i/2) (i%2)
        IO.println (slots a)
        IO.println ((List.range 4).map fun j =>
          (meet a (front p q (j/2) (j%2))).count true)
      IO.println ((meet (back p 0) (back p 1)).count true)
"""
    got=iter(execute(src,where,build))
    cases=0
    for p,q in product(range(7),repeat=2):
        sets=supports(p,q)
        for s in sets:
            assert json.loads(next(got))==sorted(s)
            assert json.loads(next(got))==[len(s&t) for t in sets]
            cases+=4
        assert len(sets[0]&sets[3])==max(q-1,0)
        assert all(not set.intersection(*group) for group in combinations(sets,3))
        assert int(next(got))==0
    assert next(got,None) is None
    print(cases,"ordered left overlaps and 49 right overlaps, including zero-length runs")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="tag-slots-") as folder:
        run(Path(folder))
