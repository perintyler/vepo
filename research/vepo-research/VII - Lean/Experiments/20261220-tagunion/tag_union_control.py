"""Verify all tag choices and their right-side products."""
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
        compile_unit("TagMeasure")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()





from itertools import combinations
from functools import lru_cache




from tag_slots_control import supports

def run(where,build=True):
    src="""import TagMeasure
open EndTrim EndTrim.Tags
def leftWords (p q mask : Nat) :=
  (((List.range 4).filter fun i => Nat.testBit mask (i/2+i%2)).flatMap
    fun i => cube (front p q (i/2) (i%2))).eraseDups
#eval do
  for p in List.range 3 do
    for q in List.range 4 do
      IO.println ((List.range 8).map fun m => (leftWords p q m).length)
"""
    got=iter(execute(src,where,build))
    cases=bad=0
    for p,q in product(range(3),range(4)):
        X,Y=2**p,2**q
        sets=supports(p,q)
        left=[]
        for m in range(8):
            a,b,c=[m>>i&1 for i in range(3)]
            words=set()
            for enabled,s in zip((a,b,b,c),sets):
                if enabled:
                    for n in range(len(s)+1):
                        words.update(combinations(sorted(s),n))
            left.append(words)
            estimate=2*X*Y*(a+2*b+c)-2*X*(a*b+b*c)-Y*(2*b+a*c)+2*a*b*c
            if q:
                assert estimate==2*len(words)
            else:
                bad+=estimate!=2*len(words)
        assert json.loads(next(got))==list(map(len,left))
        for u,v,z in product(range(8),range(8),range(3)):
            pairs={(w,k) for m,sgn in [(u,1),(v,-1)] for w in left[m]
                   for k in range(2**z) for k in [sgn*k]}
            assert len(pairs)==len(left[u|v])+(2**z-1)*(len(left[u])+len(left[v]))
            cases+=1
    assert next(got,None) is None and bad
    print("96 left unions,",cases,"products,",bad,"failures of Y/2 formula at y zero")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="tag-union-") as folder:
        run(Path(folder))
