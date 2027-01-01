"""Check the executable distance count and required marker capacity."""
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
    let t := order m
    IO.println [radius m,guard m,copies t,holes t]
    for k in List.range (2^(m*(m-1)/2)) do
      IO.println (distances m (guard m) (net k))
"""
    got=iter(execute(src,where,build))
    cases=low=0
    for m in range(5):
        t=m+4
        q,g,c,h=json.loads(next(got))
        assert [q,g,c,h]==[40*(m+1)**3*(g+1),64*t**5,16*t*t,16*t**4]
        for k in range(1<<(m*(m-1)//2)):
            ds=json.loads(next(got))
            assert sorted(ds)==sorted(data(m,g,k)[3])
            assert 2*len(ds)*c<=h and all(g<d<=q for d in ds)
            low+=2*len(ds)*c>c*m*m
            cases+=1
    assert low>0
    print(cases,"budgets,",low,"invalid when t squared is replaced by m squared")
    assert next(got,None) is None

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="graph-5-") as folder:
        run(Path(folder))
