"""Check staggered runs and crossing at a short intervening run."""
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
        compile_unit("EndSpan")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()





from itertools import combinations
from functools import lru_cache




from end_phase_control import coords

def run(where,build=True):
    src="""import EndSpan
open EndTrim
#eval do
  for a in List.range 6 do
    for b in List.range 6 do
      for c in List.range 6 do
        for n in List.range 7 do
          IO.println ([twoRuns a b,strip a++[false,false]++strip b,
            strip a++[false]++strip c++[false]++strip b].map
            fun w => (breaks w (2*n)).length)
"""
    got=iter(execute(src,where,build))
    hits=wrong=0
    for a,b,c in product(range(6),repeat=3):
        for n in range(7):
            ms=(1,)*a+(0,)+(1,)*b
            both=(1,)*a+(0,)+(1,)*c+(0,)+(1,)*b
            values=[]
            for ts,cut in [(ms,{a}),(ms,set()),(both,{a,a+1+c})]:
                s=coords(ts,cut)
                values.append(len(s-coords(ts,cut,2*n)))
            assert values==json.loads(next(got))
            assert values[0]==min(a,n)+min(b,n)
            wrong+=values[2]!=values[0]+min(c,n)
            hits+=1
    assert next(got,None) is None and wrong
    print(3*hits,"shift comparisons,",wrong,"failures of adding independent losses")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="trim-span-") as folder:
        run(Path(folder))
