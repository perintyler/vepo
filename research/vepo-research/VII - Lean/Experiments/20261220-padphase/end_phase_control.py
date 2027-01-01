"""Compare phase covers against literal feasible pairs and test the guards."""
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
        compile_unit("EndError")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()





from itertools import combinations
from functools import lru_cache




from end_trim_control import inspect

def coords(ms,removed,i=0):
    n=-i
    ones=set()
    for k,b in enumerate(ms):
        if b:
            ones.add(n+1)
        n+=2-(k in removed)
    return ones

def guards(ms,q,g):
    return len(ms)>=q+g and all(ms[:q+g]) and all(
        k+q+g<=len(ms) and all(ms[k+1:k+g+1]) and k+g<len(ms)
        for k,b in enumerate(ms) if not b)

def adjacent():
    ms=(1,)*19+(0,0)+(1,)*19
    base=coords(ms,set()) & coords(ms,set(),6)
    assert len(base)==33 and 37 in base and base<=coords(ms,{19,20})
    assert all(37 not in coords(ms,set(),i) for i in [2,4])
    assert 2**32>7*2**(40-3-10+2) and not guards(ms,3,10)

def run(where,build=True):
    src="""import EndError
open EndTrim
#eval do
  for n in List.range 6 do
    for m in List.range (2^n) do
      let ms := (List.range n).map fun i => Nat.testBit m i
      for q in [1,2] do
        IO.println (cover ms q).length
"""
    got=iter(execute(src,where,build))
    cases=positive=guarded=0
    for n in range(6):
        for m in range(2**n):
            ms=tuple(m>>i&1 for i in range(n))
            marks=[i for i,b in enumerate(ms) if not b]
            for q in [1,2]:
                d=2*q
                base=coords(ms,set())&coords(ms,set(),d)
                cost=0
                for k in range(min(len(marks),d)+1):
                    for cut in combinations(marks,k):
                        for i in range(d-k+1):
                            if k or i%2:
                                cost+=2**len(base&coords(ms,cut,i))
                assert int(next(got))==cost
                gap=0
                for pairs in inspect(ms,d,d,d).values():
                    if {(d,0),(0,d)}<=pairs and not any(
                        i+j==d and i%2==0 and 0<i<d for i,j in pairs):
                        gap+=any(max(i,j)<d for i,j in pairs)
                assert gap<=cost
                for g in range(1,n+1):
                    if guards(ms,q,g):
                        assert cost<=(d+1)*2**(n-q-g+len(marks))
                        guarded+=1
                positive+=gap>0
                cases+=1
    assert next(got,None) is None and positive and guarded
    adjacent()
    print(cases,"covers,",positive,"nonzero corrections,",guarded,"guarded, adjacent lower bound",2**32)

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="trim-phase-") as folder:
        run(Path(folder))
