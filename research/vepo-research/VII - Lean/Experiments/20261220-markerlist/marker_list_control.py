"""Compare graph schedules on small replicas including padding."""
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
        compile_unit("MarkerList")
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
    src="""import MarkerList
open EndTrim EndTrim.Layers EndTrim.Layers.Graph EndTrim.Layers.Blocks
def net (k i j : Nat) := k.testBit (j*(j-1)/2+i)
#eval do
  for m in List.range 5 do
    for k in List.range (2^(m*(m-1)/2)) do
      let ds := distances m 1 (net k)
      for r in [1,2,5] do
        IO.println (fill (stop m 1) r (r*(m+4)^2/2) ds)
"""
    got=iter(execute(src,where,build))
    cases=fillers=0
    for m in range(5):
        for k in range(1<<(m*(m-1)//2)):
            q,a,e,ds=data(m,1,k)
            for r in [1,2,5]:
                row=json.loads(next(got))
                assert len(row)==r*(m+4)**2//2
                assert all(row.count(d)==r for d in ds)
                assert all(d in ds or d==q+1 for d in row)
                fillers+=row.count(q+1)
                cases+=1
    assert fillers
    print(cases,"schedules,",fillers,"dummy gaps outside the measured range")
    assert next(got,None) is None

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="marker-3-") as folder:
        run(Path(folder))
