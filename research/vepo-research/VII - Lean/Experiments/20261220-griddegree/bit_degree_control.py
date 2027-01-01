"""Independent finite differences on integer masks and physical strings."""
from itertools import product
from math import prod
from pathlib import Path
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
        compile_unit("BitScaling")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def diff(xs):
    n=len(xs)
    assert n and n&(n-1)==0
    while len(xs)>1:
        xs=[b-a for a,b in zip(xs[::2],xs[1::2],strict=True)]
    return xs[0]

def split(bits,bs):
    for b in bs:
        head,bits=bits[:2*b],bits[2*b:]
        yield int("0"+"".join(head[::2]),2),int("0"+"".join(head[1::2]),2)
    assert not bits

def sign(b):
    return (-1)**b*(1<<max(0,b-1))

def experiment(bs):
    m=max(bs,default=0)
    parts=[]
    raw=[]
    for bits in product("01",repeat=2*sum(bs)):
        pairs=list(split(bits,bs))
        clean=all(x+y<1<<b for (x,y),b in zip(pairs,bs))
        text="1".join("0"*((x+y)<<(m-b)) for (x,y),b in zip(pairs,bs))
        assert clean==("0"*(1<<m) not in text)
        plain="1".join("0"*x+"0"*y for x,y in pairs)
        raw.append(int("0"*(1<<m) not in plain))
        parts.append(int(clean))
    top=diff(parts)
    assert top==prod(map(sign,bs))
    if any(0<b<m for b in bs):
        assert diff(raw)==0
    else:
        assert diff(raw)==top
    print(bs,len(parts),top,diff(raw))
    return len(parts)

def run(where,build=True):
    count=0
    for b in range(6):
        m=1<<b
        vals=[int(i+j<m and (i+j!=m-1 or i%2==0)) for i in range(m) for j in range(m)]
        if b:
            assert diff(vals)==0
        count+=experiment([b])
    for bs in [[],[0,0],[1,1],[1,2],[1,2,3],[2]*4,[3]*2,[0,2,0,1]]:
        count+=experiment(bs)
    assert count<1000000
    src="""import BitScaling
open Multilinear
#eval do
  for b in List.range 6 do
    IO.println (top (2*b) (test b))
  IO.println (top 12 (product [1,2,3]))
  IO.println (top 8 (product [2,2]))
"""
    results=execute(src,where,build)
    assert list(map(int,results))==[sign(b) for b in range(6)]+[8,4]
    print("input masks",count,"Lean coefficients",results)

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="degree-") as folder:
        run(Path(folder))
