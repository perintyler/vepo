"""Independent ranks, weighted matchings, and zeta expansion with exact fractions."""
from itertools import product,combinations_with_replacement
from fractions import Fraction
from functools import lru_cache
from math import comb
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
        compile_unit("CutPascal")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def rank(matrix):
    piv={}
    for row in matrix:
        v=list(map(Fraction,row))
        for i in range(len(v)):
            x=v[i]
            if x==0:
                continue
            if i not in piv:
                piv[i]=[z/x for z in v]
                break
            v=[z-x*u for z,u in zip(v,piv[i])]
    return len(piv)

def price(a,b,d):
    return min(sum(x<j for x in a)+sum(y+j<=d for y in b) for j in range(d+2))

def match(a,b,d):
    @lru_cache(None)
    def f(i,used):
        if i==len(a):
            return 0
        return max([f(i+1,used)]+[1+f(i+1,used|1<<j) for j,y in enumerate(b)
                    if not used>>j&1 and a[i]+y<=d])
    return f(0,0)

def expand(p,q,d):
    a=[i.bit_count() for i in range(1<<p)]
    b=[j.bit_count() for j in range(1<<q)]
    r=price(a,b,d)
    left=sorted(range(len(a)),key=a.__getitem__)[:r]
    right=sorted(range(len(b)),key=b.__getitem__)[:r]
    edges=list(zip(left,right[::-1],strict=True))
    assert all(a[i]+b[j]<=d for i,j in edges)
    table=[[sum((x&i)==i and (y&j)==j for i,j in edges)
            for y in range(len(b))] for x in range(len(a))]
    assert rank(table)==r
    for i in range(p+q):
        for x,row in enumerate(table):
            for y in range(len(row)):
                if (x<<q|y)>>i&1:
                    row[y]-=table[x^(1<<i>>q)][y^(1<<i&((1<<q)-1))]
    assert all(v==int((x,y) in edges) for x,row in enumerate(table) for y,v in enumerate(row))
    return r

def run(where,build=True):
    families=[a for n in range(4) for a in combinations_with_replacement(range(4),n)]
    count=0
    for a,b,d in product(families,families,range(8)):
        assert price(a,b,d)==match(a,b,d)
        count+=1
    cases=list(product(range(5),range(5),range(10)))
    src="""import CutPascal
open Multilinear.Cut
#eval do
  for p in List.range 5 do
    for q in List.range 5 do
      IO.println ((List.range 10).map (formula p q))
"""
    got=[k for line in execute(src,where,build) for k in json.loads(line)]
    for (p,q,d),k in zip(cases,got,strict=True):
        assert k==expand(p,q,d)
        assert k==min(sum(comb(p,i) for i in range(j))+sum(comb(q,i) for i in range(d+1-j))
                      for j in range(d+2))
    assert expand(3,3,2)==5 and expand(1,1,1)==2
    assert expand(0,0,0)==1 and price([0,0],[0],0)==1
    assert min(sum(x<j for x in [0,0])+sum(y<=max(0,0-j) for y in [0])
               for j in range(2))==1
    assert price([0],[0,0],0)==1
    assert min(sum(x<j for x in [0])+sum(y<=max(0,0-j) for y in [0,0])
               for j in range(2))==2
    assert count+len(cases)<1000000
    print("weighted support patterns",count,"cut ranks",len(cases),"truncation error",2,1)

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="cut-price-") as folder:
        run(Path(folder))
