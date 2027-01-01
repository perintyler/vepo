"""Test the two-world construction by exact integer comparisons."""
from collections import Counter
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
        compile_unit("TransitionMenu")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def upper_and_lower(t,i,b):
    # Enclose ((t-1)/(t-i))^b using outward rounding after each multiplication.
    base=1<<128
    down=lambda v: v//base
    up=lambda v: (v+base-1)//base
    l=(t-1)*base//(t-i)
    h=l+1
    x=y=base
    while b:
        if b%2:
            x,y=down(x*l),up(y*h)
        b//=2
        l,h=down(l*l),up(h*h)
    return x//base,(y+base-1)//base

def run(where,build=True):
    late=early=0
    for t in range(64,161):
        for b in (0,1,t//3,t,3*t,4*t,5*t,8*t):
            a,e,f,c=[(t-i)**b for i in range(1,5)]
            level=min(t,a//c)
            assert 12*(a-c)**2<=48*level*c*a or level==t
            if a<64*e:
                assert level<=2**24
                early+=1
                continue
            d=4*t*c//a+1
            rem=t-10*d
            j=3*rem%4
            m=(rem-3*j)//4
            assert 1<=m and 4*m+3*j+10*d==t
            left=[4]*m+[3]*j+[2,2,2,4]*d
            right=[4]*m+[3]*j+[1,3,3,3]*d
            assert max(left)==max(right)==4 and len(left)==len(right)
            assert sum(x*x for x in left)==sum(x*x for x in right)
            score=lambda xs: sum(x*(t-x)**b for x in xs)
            assert 5*score(left)<3*score(right)
            n=(t+30*d-1)//(30*d)
            assert level<=240*n
            late+=1
    t=1<<26
    assert upper_and_lower(t,2,5*t)[0]>=64
    lower,upper=upper_and_lower(t,4,5*t)
    assert 1<lower<=upper<t and upper-lower<=1
    src="""import TransitionMenu
open Occupancy.Marginal.Transition
#eval do
  for u in [low,high] do
    IO.println (world 1 1 1 u)
"""
    for l,counts in zip(execute(src,where,build),([2,2,2,4],[1,3,3,3]),strict=True):
        assert list(Counter(json.loads(l)).values())==[4,3]+counts
    print("late",late,"early",early,"intermediate fixed-point enclosure",lower,upper)

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="transition-") as folder:
        run(Path(folder))
