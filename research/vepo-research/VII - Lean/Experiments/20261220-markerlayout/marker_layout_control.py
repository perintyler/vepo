"""Compare small compiled masks with the affine intersection count."""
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
        compile_unit("MarkerLayout")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()





from itertools import combinations
from functools import lru_cache




def samples():
    for q in range(1,5):
        for g in range(q+1):
            for k in [1,2]:
                for b in range(1<<(q-g)):
                    yield q,g,k,[g+i+1 for i in range(q-g) if b>>i&1]

def run(where,build=True):
    src="""import MarkerLayout
open EndTrim EndTrim.Layers EndTrim.Layers.Graph EndTrim.Layers.Blocks
def inspect (q g k : Nat) (ds : List Nat) : IO Unit := do
  let ms := make q g (fill q k (k*ds.length+1) ds)
  IO.println ((List.range (2^(q-1))).map fun b =>
    let xs := (shifts q).filter fun i => Nat.testBit b (i-1)
    (Window.shared ms q xs).count true)
#eval do
"""+''.join(f"  inspect {q} {g} {k} {ds}\n" for q,g,k,ds in samples())+"""
"""
    got=iter(execute(src,where,build))
    count=positive=small=0
    for q,g,k,ds in samples():
        row=json.loads(next(got))
        gaps=ds*k+[q+1]
        marks=[]
        p=g
        for d in gaps:
            marks.extend((p+q,p+q+d))
            p+=q+1+d
        p+=q+max(0,g-1)
        for b,dim in enumerate(row):
            shifts=[0,*(i for i in range(1,q) if b>>(i-1)&1),q]
            e=sum(y-x in ds for x,y in combinations(shifts,2))
            mass=len(marks)*len(shifts)
            assert dim==p-q-mass+k*e
            assert dim==p-q-len({x-i for i in shifts for x in marks})
            small+=mass>p-q
            positive+=dim>0
            count+=1
    assert small and positive
    print(count,"compiled intersections,",positive,"positive dimensions,",small,"below Nat room")
    assert next(got,None) is None

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="marker-4-") as folder:
        run(Path(folder))
