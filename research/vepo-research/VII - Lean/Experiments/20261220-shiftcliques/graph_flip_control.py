"""Check both lifts and the size-zero exception."""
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
        compile_unit("GraphBoth")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()





from itertools import combinations
from functools import lru_cache




def run(where,build=True):
    src="""import GraphBoth
open EndTrim.Layers EndTrim.Layers.Graph
#eval do
  for m in List.range 10 do
    for n in List.range (m+1) do
      for xs in picks n (List.range m) do
        let ys := lift m 2 xs
        IO.println [xs,ys,flip (stop m 2) ys]
"""
    got=iter(execute(src,where,build))
    cases=equal=0
    for m in range(10):
        q=120*(m+1)**3
        for _ in range(2**m):
            xs,ys,zs=json.loads(next(got))
            assert ys==[3*(16*(m+1)**3+i+(m+1)*i*i) for i in xs]
            assert zs==[q-y for y in reversed(ys)]
            assert (ys==zs)==(xs==[])
            equal+=ys==zs
            cases+=1
    print(cases,"lifts,",equal,"empty exceptions")
    assert next(got,None) is None

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="graph-3-") as folder:
        run(Path(folder))
