"""Check fixed conjunction batches on independent co-singleton profiles."""
import ast
import os
from itertools import combinations,product
from pathlib import Path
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
        compile_unit("RookRectangle")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def passes(x,y,t):
    return x!=t[0] and y!=t[1]

def distinct(points,tests):
    return len({tuple(passes(x,y,t) for t in tests) for x,y in points})==len(points)

def smaller(m,n,points,size):
    if not size:
        return 0
    family=set(product(range(m+1),range(n+1)))-{(m,n)}
    diffs=list(combinations(points,2))
    masks=[sum(1<<i for i,(p,q) in enumerate(diffs)
               if passes(*p,t)!=passes(*q,t)) for t in sorted(family)]
    all_pairs=(1<<len(diffs))-1
    count=0
    for choice in combinations(masks,size-1):
        seen=0
        for bitset in choice:
            seen|=bitset
        assert seen!=all_pairs
        count+=1
    return count

def run(where,build=True):
    cases=[(m,n) for m in range(1,6) for n in range(1,min(4,m)+1)]
    examples=cases+[(6,6),(7,5),(8,7),(20,3),(12,1)]
    src="""import RookRectangle
open Rook
#eval IO.println (make 0)
#eval do
  for (m,n) in (EXAMPLES : List Probe) do
    IO.println (construct m n)
""".replace("EXAMPLES",str(examples))
    empty,*lines=execute(src,where,build)
    assert ast.literal_eval(empty)==[]
    count=0
    for (m,n),line in zip(examples,lines,strict=True):
        bs=ast.literal_eval(line)
        size=min(m+n-2,m+n//2)
        points=list(product(range(m),range(n)))
        assert len(bs)==size and distinct(points,bs)
        for i in range(len(bs)):
            reduced=bs[:i]+bs[i+1:]
            assert not distinct(points,reduced+reduced+[(m,n)])
        if (m,n) in cases:
            count+=smaller(m,n,points,size)
        if (m,n)==(20,3):
            assert size<2*m-n
            assert not distinct(points,[p for p in bs if p[1]<n])
        if (m,n)==(6,6):
            assert size==9
            assert distinct([(i,i) for i in range(n)],[(i,i) for i in range(n-1)])
        print(m,n,size,len(points))
    assert 0<count<1000000
    print("maximal smaller subsets",count,"small grids",len(cases),"attainments",len(examples)+1)

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="rook-") as folder:
        run(Path(folder))
