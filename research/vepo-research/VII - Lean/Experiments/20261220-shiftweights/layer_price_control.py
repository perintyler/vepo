"""Check formula and scope for each intersection multiplicity."""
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
        compile_unit("LayerPrice")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()





from itertools import combinations
from functools import lru_cache



OPEN="""
open EndTrim.Layers
"""

def run(where,build=True):
    src="import LayerPrice"+OPEN+"""
#eval do
  for n in List.range 8 do
    for k in [1,2,7] do
      let d := k * (max (pairs n+1) (n+3))
      let p := d*(n+3)
      IO.println [scale p d k n,d,p]
      for j in List.range (n+2) do
        IO.println ((List.range (pairs j+1)).map fun e => exponent p d k j e)
"""
    got=iter(execute(src,where,build))
    count=0
    for n,k in product(range(8),[1,2,7]):
        s,d,p=json.loads(next(got))
        assert s==p-(n+2)*d+k*((n+2)*(n+1)//2)
        for j in range(n+2):
            cap=(j+2)*(j+1)//2
            row=json.loads(next(got))
            assert row==[p-(j+2)*d+k*e for e in range(cap+1)]
            if j<n:
                assert min(row)>=s+k
            elif j==n:
                assert row[-1]==s and max(row[:-1])<=s-k
            else:
                assert max(row)<=s-k
            count+=len(row)
    assert next(got,None) is None
    # One bit below the earlier-layer spacing threshold.
    n,k=2,5
    d=k*7-1
    assert d-k*6<k
    print(count,"exponents, and a failed divisibility threshold below the chosen budget")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="layer-price-") as folder:
        run(Path(folder))
