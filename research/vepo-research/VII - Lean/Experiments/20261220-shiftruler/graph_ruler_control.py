"""Test positive gaps and a false square ruler."""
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
        compile_unit("GraphAnchor")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()





from itertools import combinations
from functools import lru_cache




def run(where,build=True):
    src="""import GraphAnchor
open EndTrim.Layers EndTrim.Layers.Graph
#eval do
  for m in List.range 97 do
    for g in [0,1,5] do
      IO.println ((List.range m).map (anchor m g))
"""
    got=iter(execute(src,where,build))
    total=0
    for m,g in product(range(97),[0,1,5]):
        xs=json.loads(next(got))
        assert xs==[(16*(m+1)**3+i+(m+1)*i*i)*(g+1) for i in range(m)]
        ds=[b-a for a,b in combinations(xs,2)]
        assert len(set(ds))==len(ds)
        assert all(g<d<(m+1)**3*(g+1) for d in ds)
        total+=len(ds)
    assert 5**2-1==7**2-5**2
    print(total,"differences, square-only collision at 24")
    assert next(got,None) is None

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="graph-1-") as folder:
        run(Path(folder))
