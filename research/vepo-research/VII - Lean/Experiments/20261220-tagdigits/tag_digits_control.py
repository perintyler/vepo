"""Stress centered unpacking at both sides of every carry."""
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
        compile_unit("TagWidth")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()





from itertools import combinations
from functools import lru_cache




def run(where,build=True):
    src="""import TagWidth
open EndTrim.Tags
#eval do
  for t in ([7,8,13,16,32,64] : List Int) do
    let h := (t-1)/2
    let options := [-h,-1,0,1,h]
    for e in options do
      for b in options do
        for c in options do
          for k in ([-3,0,5] : List Int) do
            IO.println (decode t (e+t*(b+t*(c+t*k))))
  IO.println (decode 12 6)
"""
    got=iter(execute(src,where,build))
    wrong=cases=0
    for t in [7,8,13,16,32,64]:
        h=(t-1)//2
        for e,b,c in product([-h,-1,0,1,h],repeat=3):
            for k in [-3,0,5]:
                n=e+t*(b+t*(c+t*k))
                target=e+2*b-c
                assert int(next(got))==target
                wrong+=n%t+2*(n//t%t)-(n//t**2%t)!=target
                cases+=1
    assert int(next(got))==-4 and wrong and next(got,None) is None
    print(cases,"centered tests,",wrong,"unsigned failures, base 12 tie decodes to -4")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="tag-digits-") as folder:
        run(Path(folder))
