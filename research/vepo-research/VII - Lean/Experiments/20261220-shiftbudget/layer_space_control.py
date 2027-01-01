"""Compare explicit polynomial choices against integer height bounds."""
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
        compile_unit("LayerExplicit")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()





from itertools import combinations
from functools import lru_cache



OPEN="""
open EndTrim.Layers
"""

def run(where,build=True):
    src="import LayerExplicit"+OPEN+"""
#eval do
  for t in (List.range 77).map (·+4) do
    for l in [1,t,4*t^3] do
      let q := distance t l
      IO.println [copies t,holes t,spacing t,q,digits q,digits (2*q)]
"""
    got=iter(execute(src,where,build))
    checked=0
    for t in range(4,81):
        for l in [1,t,4*t**3]:
            k,d,g,q,y,z=json.loads(next(got))
            assert (k,d,g,q)==(16*t**2,16*t**4,64*t**5,10*l*(64*t**5+1))
            assert y==q.bit_length() and z==(2*q).bit_length()<=14+8*t
            for n in range(t-3):
                pairs=(n+2)*(n+1)//2
                assert k>=y*(n+1)+2 and d>=k*max(pairs+1,n+3)
                assert (n+3)*d+z+2<=g+k*pairs
                checked+=1
    assert next(got,None) is None
    print(checked,"polynomial budgets, worst q",q,"with no large instance allocated")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="layer-space-") as folder:
        run(Path(folder))
