"""Compare full Lean text counts with independent parsing and per-word weights."""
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
        compile_unit("TagAggregate")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()





from itertools import combinations
from functools import lru_cache




from end_query_control import count,decorate,predicted
from end_trim_control import inspect

def run(where,build=True):
    src="""import TagAggregate
open EndTrim EndTrim.Tags
#eval do
  for n in List.range 4 do
    for i in List.range (2^n) do
      let ms := (List.range n).map fun j => Nat.testBit i j
      for (p,q,r) in [(0,1,0),(1,1,1),(1,2,0),(0,1,2)] do
        IO.println (EndTrim.Tags.count ms 4 p q r)
"""
    got=iter(execute(src,where,build))
    cases=seen=wrong=0
    for n in range(4):
        for i in range(2**n):
            ms=tuple(i>>j&1 for j in range(n))
            rows=inspect(ms,4,4,4)
            for p,q,r in [(0,1,0),(1,1,1),(1,2,0),(0,1,2)]:
                value,vis=count(decorate(ms,4,p,q,r),4)
                expected=sum(predicted(s,4,p,q,r) for s in rows.values())
                assert value==expected==int(next(got))
                wrong+=value!=sum(predicted({pair},4,p,q,r) for s in rows.values() for pair in s)
                cases+=1
                seen+=vis
    assert next(got,None) is None and wrong
    print(cases,"decorations,",seen,"parser states,",wrong,"failures of summing by explanation")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="tag-total-") as folder:
        run(Path(folder))
