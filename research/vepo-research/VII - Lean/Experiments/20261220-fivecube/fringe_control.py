"""Exact tiny product depths and direct comparison with Lean adaptive traces."""
from pathlib import Path
from itertools import product
from functools import lru_cache
from collections import Counter
import json
import os
import re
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
        compile_unit("PaddingCube")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def oracle(points,qs):
    return tuple(sum(1<<i for i,p in enumerate(points) if q(p)) for q in qs)

def depth(points,qs):
    masks=oracle(points,qs)
    @lru_cache(None)
    def cost(sub):
        if sub.bit_count()<=1:
            return 0
        return 1+min(max(cost(sub&m),cost(sub&~m))
                     for m in masks if sub&m and sub&~m)
    n=cost((1<<len(points))-1)
    return n,cost.cache_info().currsize

def neg(points,queries):
    value=0
    for x in points:
        rivals={y for y in points if y!=x and all(q(y) for q in queries if q(x))}
        if rivals:
            value=max(value,1 if any(not q(x) and all(q(y) for y in rivals)
                                      for q in queries) else 2)
    return value

def small():
    dom=[[x for x in range(4) if i>>x&1] for i in range(1,16)]
    qs=[lambda x: True,lambda x: bool(x&1),lambda x: bool(x&2)]
    checks=sharp=0
    for a,b in product(dom,repeat=2):
        f=[lambda p,q=q,r=r:q(p[0]) and r(p[1]) for q,r in product(qs,repeat=2)]
        cost,num=depth(list(product(a,b)),f)
        da,db=depth(a,qs)[0],depth(b,qs)[0]
        lower=max(neg(a,qs)+db,neg(b,qs)+da)
        assert lower<=cost<=da+db
        if lower==da+db:
            sharp+=1
        checks+=num
    print("products",len(dom)**2,"subproblems",checks,"matched bounds",sharp)
    return checks

def interior(x,m):
    if x==m:
        return 1
    return m.bit_length()

def joint(i,j,a,b):
    if i<1<<a and j<1<<b:
        return a+b+1
    if j<1<<b:
        return b+2
    return 2+interior(i,1<<a)

def shell():
    pts=list(product(range(5),repeat=3))
    def match(x,y):
        return all(u+v<5 for u,v in zip(x,y))
    def pos(ps,q):
        return sum(match(p,q) for p in ps)
    roots=[q for q in pts if 61<=pos(pts,q)<=64]
    assert roots==[(1,1,1)]
    rest=[x for x in pts if not match(x,roots[0])]
    sizes=sorted({pos(rest,q) for q in pts})
    assert len(rest)==61 and not any(29<=n<=32 for n in sizes)
    print("first probe",roots,"remainder",len(rest),"second sizes",sizes)
    return len(pts)*(len(pts)+len(rest))

def run(where,build=True):
    count=small()+shell()
    src="""import PaddingCube
open Comparator Comparator.Search Transcript
def run (ds : List Nat) (t : Cube.Problem ds) : List Nat :=
  (states ds).map fun x =>
    let f := answer ds x
    if (states ds).all (fun q => f q == answer ds (readout f t) q)
    then (trace f t).length else 1000
def bits : (n : Nat) → Cube.Problem (List.replicate n 1 ++ [4,4,4])
  | 0 => Cube.eight
  | n+1 => descend (m:=1) (ds:=List.replicate n 1 ++ [4,4,4]) (bisect 1 1 0) (bits n)
"""
    want=[]
    for a,b in product(range(1,5),range(2,5)):
        src+=f"#eval IO.println (run [2^{a},2^{b}] (Fringe.search {a} {b}))\n"
        lengths=[joint(i,j,a,b) for i,j in product(range(2**a+1),range(2**b+1))]
        assert max(lengths)==a+b+1
        want.append(lengths)
    base=[interior(i,4)+joint(j,k,2,2) for i,j,k in product(range(5),repeat=3)]
    for n in range(3):
        src+=f"#eval IO.println (run _ (bits {n}))\n"
        lengths=[k+n for k in base]*(1<<n)
        assert max(lengths)==n+8
        want.append(lengths)
    for line,ls in zip(execute(src,where,build),want,strict=True):
        got=json.loads(line)
        assert got==ls,(len(ls),got[:15],ls[:15])
        count+=len(ls)**2
        print("states",len(ls),"trace lengths",sorted(Counter(ls).items()))
    assert count<1000000
    print("checks",count,"Lean traces",sum(map(len,want)))

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="fringe-") as folder:
        run(Path(folder))
