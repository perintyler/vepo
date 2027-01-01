"""Compare shift scores with direct clique enumeration."""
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
        compile_unit("GraphDouble")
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
    src="""import GraphDouble
open EndTrim.Layers EndTrim.Layers.Graph
#eval do
  for m in List.range 5 do
    let q := stop m 1
    let a := lift m 1 (List.range m)
    for n in List.range (2*m+1) do
      for xs in picks n (a++flip q a) do
        IO.println [xs,gaps (endsAt q xs)]
"""
    got=iter(execute(src,where,build))
    cases=selections=0
    for m in range(5):
        rows=[json.loads(next(got)) for _ in range(4**m)]
        for k in range(1<<(m*(m-1)//2)):
            q,a,edges,ds=data(m,1,k)
            counts=[0]*(2*m+1)
            for xs,gaps in rows:
                n=len(xs)
                assert gaps==[j-i for i,j in combinations([0,*xs,q],2)]
                counts[n]+=sum(d in ds for d in gaps)==(n+2)*(n+1)//2
                selections+=1
            assert counts[0]==1
            for n in range(1,2*m+1):
                orig=sum(all(pair in edges for pair in combinations(s,2))
                         for s in combinations(range(m),n))
                assert counts[n]==2*orig
                cases+=1
    print(cases,"positive sizes,",selections,"candidate scores")
    assert next(got,None) is None

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="graph-4-") as folder:
        run(Path(folder))
