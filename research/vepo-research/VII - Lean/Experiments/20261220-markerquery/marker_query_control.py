"""Verify polynomial bounds and direct branches without allocating the large requests."""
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
        compile_unit("MarkerVector")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()





from itertools import combinations
from functools import lru_cache




def run(where,build=True):
    src="""import MarkerVector
open EndTrim EndTrim.Layers EndTrim.Layers.Graph EndTrim.Layers.Blocks
#eval do
  for m in List.range 129 do
    IO.println [radius m,deficit m,holes (order m),middleBound m,ceilingSites m]
    let e : Network := fun _ _ => false
    IO.println [readAll m e 0 0,readAll m e 42 (m+1)]
"""
    got=iter(execute(src,where,build))
    sizes=[]
    for m in range(129):
        q,d,h,p,z=json.loads(next(got))
        t=m+4
        assert q==40*(m+1)**3*(64*t**5+1) and d==2*q
        assert h==16*t**4 and p==(h+3)*(q+1)
        assert z==7*(p+2*d)+31
        assert json.loads(next(got))==[1,0]
        sizes.append(z)
    assert sizes==sorted(set(sizes))
    print(len(sizes),"bounds, first two",sizes[:2],", 258 direct branches")
    assert next(got,None) is None

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="marker-5-") as folder:
        run(Path(folder))
