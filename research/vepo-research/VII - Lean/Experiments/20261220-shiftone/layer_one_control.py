"""Exercise signed decoding on synthetic layers with a known distance graph."""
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
        compile_unit("LayerDirect")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()





from itertools import combinations
from functools import lru_cache



OPEN="""
open EndTrim.Layers
"""

def cases():
    for q in range(2,7):
        K=16
        D=K*max(q+1,11)
        P=(q+3)*D
        for E in [set(),{q},{1,q-1,q},set(range(1,q+1))]:
            exact=[]
            v=0
            for j in range(q):
                good=0
                for xs in combinations(range(1,q),j):
                    e=sum(b-a in E for a,b in combinations((0,*xs,q),2))
                    good+=e==(j+2)*(j+1)//2
                    v+=(-1)**j*2**(P-(j+2)*D+K*e)
                exact.append(good)
            for n in range(min(q,4)):
                scale=P-(n+2)*D+K*((n+2)*(n+1)//2)
                for err in [0,2**(scale-2)]:
                    yield q,K,D,P,n,v-err,exact[n]

def run(where,build=True):
    # Synthetic digits isolate arithmetic. These lists only supply P and D.
    src="import LayerDirect"+OPEN+"""
def checkLayer (q k d p n : Nat) (u : Int) : IO Unit := do
  let ms := List.replicate d false ++ List.replicate (p+q-d) true
  let z : Int := 2^EndTrim.Tags.width ms (2*q)
  IO.println (recoverOne ms q k n (u + 3*z^3).toNat)
#eval do
"""
    samples=list(cases())
    for q,k,d,p,n,u,m in samples:
        src+=f"  checkLayer {q} {k} {d} {p} {n} ({u})\n"
    got=list(map(int,execute(src,where,build)))
    assert got==[s[-1] for s in samples] and min(got)==0 and max(got)>1
    print(len(got),"synthetic cases including a quarter-scale perturbation, max",max(got))

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="layer-one-") as folder:
        run(Path(folder))
