"""Check all endpoint neighbors and cross gaps for small graphs."""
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
        compile_unit("GraphDistances")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()





from itertools import combinations
from functools import lru_cache




def data(m,g,k):
    w=(m+1)**3*(g+1)
    q=40*w
    a=[16*w+(i+(m+1)*i**2)*(g+1) for i in range(m)]
    edges={(i,j) for j in range(m) for i in range(j) if k>>(j*(j-1)//2+i)&1}
    ds={q,*a,*(q-x for x in a),*(a[j]-a[i] for i,j in edges)}
    return q,a,edges,ds

def run(where,build=True):
    src="""import GraphDistances
open EndTrim.Layers EndTrim.Layers.Graph
def net (k i j : Nat) := k.testBit (j*(j-1)/2+i)
#eval do
  for m in List.range 5 do
    for g in [0,1,7] do
      for k in List.range (2^(m*(m-1)/2)) do
        IO.println (distances m g (net k))
"""
    got=iter(execute(src,where,build))
    cases=cross=0
    for m,g in product(range(5),[0,1,7]):
        for k in range(1<<(m*(m-1)//2)):
            q,a,_,ds=data(m,g,k)
            values=json.loads(next(got))
            assert sorted(values)==sorted(ds)
            assert {x for x in values if q-x in ds}==set(a+[q-x for x in a])
            assert all(g<d<=q for d in ds)
            for x,y in product(a,repeat=2):
                d=q-x-y
                assert 3*q<20*d<=4*q and d not in ds
                cross+=1
            cases+=1
    print(cases,"graphs with spacing,",cross,"excluded cross gaps")
    assert next(got,None) is None

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="graph-2-") as folder:
        run(Path(folder))
