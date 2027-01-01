"""Test positions, degenerate sizes and repeated-index multiplicity."""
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
        compile_unit("GraphTwice")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()





from itertools import combinations
from functools import lru_cache




def run(where,build=True):
    src="""import GraphTwice
open EndTrim.Layers EndTrim.Layers.Graph
#eval do
  for q in List.range 12 do
    for n in List.range 13 do
      IO.println (picks n (shifts q))
  IO.println (picks 1 [4,4])
"""
    got=iter(execute(src,where,build))
    cases=rows=0
    for q,n in product(range(12),range(13)):
        expected=list(combinations(range(1,q),n))
        actual=json.loads(next(got))
        assert sorted(map(tuple,actual))==expected
        cases+=1
        rows+=len(actual)
    assert json.loads(next(got))==[[4],[4]]
    print(cases,"layers,",rows,"strict sublists, duplicate control passed")
    assert next(got,None) is None

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="graph-0-") as folder:
        run(Path(folder))
