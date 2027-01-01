"""Compute both optima from table coefficients, independently of the generating trees."""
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
        compile_unit("AdaptiveSpectrum")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()





from itertools import combinations
from functools import lru_cache

PRE="""
open CutModel CutModel.Alignment.Residual.PairwiseCost.Adaptive
open CutModel.Alignment.Residual.PairwiseCost.Adaptive.Sharp
def one : Plan := .ask 0 .leaf .leaf
def arm : Plan := .ask 0 one .leaf
def full : Plan := .ask 0 one one
def assignment (n : Nat) : Bits := fun i => n.testBit i
"""


def active(k,x):
    return [0]+([2] if x&1 and k==3 else [1] if not x&1 and k>=2 else []) if k else []


def amount(k,x):
    return 2*sum(x>>(3*j)&7==3 for j in active(k,x))


def ready(vals):
    c=list(vals)
    bits=[1<<j for j in range(len(c).bit_length()-1)]
    for b in bits:
        for i in range(len(c)):
            if i&b:
                c[i]-=c[i-b]
    if any(a and i.bit_count()>2 for i,a in enumerate(c)):
        return False
    edges=[(a,b,c[a+b]>0) for a,b in combinations(bits,2) if c[a+b]]
    return any(all(bool(s&a)^bool(s&b)==p for a,b,p in edges) for s in range(len(c)))


def optima(vals):
    n=len(vals).bit_length()-1

    @lru_cache(None)
    def ok(mask,pin):
        return ready([v for i,v in enumerate(vals) if i&mask==pin])

    @lru_cache(None)
    def depth(mask,pin):
        if ok(mask,pin):
            return 0
        return 1+min(max(depth(mask|b,pin),depth(mask|b,pin|b))
                     for b in (1<<i for i in range(n)) if not mask&b)

    def works(mask):
        return all(ok(mask,x) for x in range(len(vals)) if x&mask==x)

    return depth(0,0),next(m.bit_count() for m in sorted(range(len(vals)),key=int.bit_count)
                           if works(m))


def run(where,build=True):
    src="import AdaptiveSpectrum"+PRE+"""
#eval do
  for p in [Plan.leaf,one,arm,full] do
    IO.println [depth (label p 0),size (label p 0)]
    IO.println ((List.range (2^(3*size p))).map fun x => bill p 0 (assignment x))
"""
    got=iter(execute(src,where,build))
    for k in range(4):
        pair=json.loads(next(got))
        vals=json.loads(next(got))
        assert vals==[amount(k,x) for x in range(1<<(3*k))]
        assert optima(vals)==tuple(pair)==(min(k,2),k)
    assert next(got,None) is None
    triangle=[sum(((x>>i)&1)*((x>>j)&1) for i,j in combinations(range(3),2))
              for x in range(8)]
    assert optima(triangle)==(1,1)
    assert optima([-v for v in triangle])==(0,0)
    print("Optima (0,0), (1,1), (2,2), (2,3), plus opposite-sign triangle controls")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="adaptive-spectrum-") as folder:
        run(Path(folder))
