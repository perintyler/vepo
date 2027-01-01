"""Decode one distinct-text count and compare with literal trims."""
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
        compile_unit("EndFinal")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()





from itertools import combinations
from functools import lru_cache




from end_trim_control import inspect,statistics
from end_phase_control import coords
from collections import defaultdict

def count(ms,d):
    # Index 3i starts site i. States 3i+1 and 3i+2 wait for a bit, or for zero.
    target=3*len(ms)
    reach={frozenset({0}):1}
    seen=0
    for step in range(2*len(ms)-d):
        nxt=defaultdict(int)
        for states,amount in reach.items():
            seen+=1
            zero=set()
            one=set()
            for j in states:
                i,k=divmod(j,3)
                if k:
                    zero.add(3*i+3)
                    if k==1:
                        one.add(3*i+3)
                elif j<target:
                    if ms[i]:
                        zero.add(j+1)
                    else:
                        zero.add(j+2)
                        if 2*i-step<d:
                            zero.add(j+3)
            if zero:
                nxt[frozenset(zero)]+=amount
            if one:
                nxt[frozenset(one)]+=amount
        reach=nxt
    return sum(n for s,n in reach.items() if target in s),seen

def decorate(ms,d,x,y,z):
    return (0,)+(1,)*x+(0,)+(1,)*y+(0,)*(d-2)+ms+(0,)*(d-1)+(1,)*z+(0,)

def decode(n,L):
    T=1<<L
    digits=[]
    for _ in range(3):
        r=(n+T//2)%T-T//2
        digits.append(r)
        n=(n-r)//T
    e,b,c=digits
    return e+2*b-c

def side(p,x,y):
    a,b,c=[any(k<=i<=k+d0-2 for i,d0 in p) for k in range(3)]
    return (2**(x+y)*(a+2*b+c)-2**x*(a*b+b*c)-
            2**(y-1)*(2*b+a*c)+a*b*c)

def predicted(p,d,x,y,z):
    def left(l,r):
        return side([(i,d) for i,j in p if l<=j<=r],x,y)
    return left(0,d)+(2**z-1)*(left(0,d-1)+left(1,d))

def falseExtreme():
    ms=(1,)*10+(0,1,0,1,0)+(1,)*10
    support=coords(ms,set(),4)&coords(ms,{10,12},0)
    pairs=set()
    for k in range(4):
        for cut in combinations([10,12,14],k):
            for i in range(5-k):
                if support<=coords(ms,cut,i):
                    pairs.add((i,4-k-i))
    assert {i for i,j in pairs}=={0,4} and (0,4) not in pairs
    print("Left-only false positive",sorted(pairs))

def run(where,build=True):
    src="""import EndFinal
open EndTrim
#eval do
  for n in List.range 4 do
    for m in List.range (2^n) do
      let ms := (List.range n).map fun i => Nat.testBit m i
      IO.println (signed ms 3 3 4)
"""
    got=iter(execute(src,where,build))
    cases=steps=fail=positive=0
    for d in [4,5,6]:
        for n in list(range({4:5,5:4,6:3}[d]))+([7,9] if d==4 else []):
            for m in (range(2**n) if n<7 else [2**n-1-2**(n//2)]):
                ms=tuple(m>>i&1 for i in range(n))
                p=inspect(ms,d,d,d)
                u=statistics(p,d,d)[0]
                if d==4 and n<4:
                    assert int(next(got))==u
                L=2*n+4*d+8
                x,y,z=L,2*L+1,4*L
                val,vis=count(decorate(ms,d,x,y,z),d)
                assert val==sum(predicted(s,d,x,y,z) for s in p.values())
                assert decode(val,L)==u
                fail+=decode(val,1)!=u
                cases+=1
                steps+=vis
                positive+=u>0
    assert next(got,None) is None and fail and positive,(cases,steps,fail,positive)
    falseExtreme()
    print(cases,"one-call tests,",positive,"positive,",fail,"bad radix failures,",steps,"subset states")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="trim-query-") as folder:
        run(Path(folder))
