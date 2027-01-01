"""Check overlap with and without occurrence identifiers."""
from itertools import product
from collections import Counter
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
        compile_unit("PairWord")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def run(where,build=True):
    src="""import PairWord
open Occupancy.Marginal Occupancy.Marginal.Stop.Sharp
def row (t w : Nat) := (List.range t).map (fun i => (w/2^i)%2)
#eval do
  for t in List.range 5 do
    for u in List.range (2^t) do
      for v in List.range (2^t) do
        let x := row t u
        let y := row t v
        IO.println ((privatePart (report x) (report y)).length,(privatePart (counted x) (counted y)).length)
"""
    expected=[]
    strict=0
    for t in range(5):
        rows=[[(w>>i)&1 for i in range(t)] for w in range(2**t)]
        for x,y in product(rows,repeat=2):
            a,b=Counter(x),Counter(y)
            i=sum(p!=q or a[p]!=b[q] for p,q in zip(x,y))
            c=sum(a[p]!=b[p] for p in x)
            assert c<=i
            strict+=int(c<i)
            expected.append(str((i,c)))
    assert strict>0 and execute(src,where,build)==expected
    x,y=[0]*5+[1],[0,0]+[1]*4
    gain=lambda l: sum((len(l)-l.count(i))**6 for i in l)
    assert set(x)==set(y) and 3*gain(x)>5*gain(y)
    assert min(x.count(0),y.count(1))>=4
    print("ordered pairs",len(expected),"strict reductions in private count",strict)

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="paircost-") as folder:
        run(Path(folder))
