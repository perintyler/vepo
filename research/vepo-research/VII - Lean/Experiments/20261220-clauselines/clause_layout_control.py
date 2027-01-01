"""Compare Boolean clauses, rendered records and exact edit costs."""
from itertools import product
from pathlib import Path
import os
import re
import json
import subprocess
import tempfile

from alternating_control import lcs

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
        compile_unit("BinaryCost")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




PRELUDE="""
open CutModel CutModel.Alignment CutModel.Alignment.Residual CutModel.Alignment.Residual.Alternating
def letters (cs : Formula) (ls : Clause) (x : Bits) :=
  (render (file cs ls) x).map (fun c => if c=a then 0 else 1)
def assignment (n : Nat) : Bits := fun i => n.testBit i
def inspectFile (cs : Formula) (ls : Clause) (x : Bits) : IO Unit := do
  let w := render (file cs ls) x
  let t := target cs.length
  IO.println (letters cs ls x)
  IO.println (w.length+t.length-2*fast w t)
"""

def dist(w,m):
    return len(w)+2*m-2*lcs(w,[0,1]*m)


def run(where,build=True):
    src="import BinaryCost"+PRELUDE+"""
#eval do
  let ls : List Clause := [[],[(0,true)],[(0,false),(0,true)],[(1,true),(1,true)],[(1,false),(0,true)]]
  for cs in ([] :: ls.flatMap (fun p => ls.map (fun q => [p,q]))) do
    for us in [[],[(0,true),(1,false)]] do
      for x in List.range 4 do
        inspectFile cs us (assignment x)
"""
    got=iter(execute(src,where,build))
    ls=[[],[(0,1)],[(0,0),(0,1)],[(1,1),(1,1)],[(1,0),(0,1)]]
    n=0
    for cs in [()]+list(product(ls,repeat=2)):
        for us in [[],[(0,1),(1,0)]]:
            for x in range(4):
                def count(c):
                    return sum((x>>i)&1==b for i,b in c)
                k=list(map(count,cs))
                size=sum(map(len,cs))
                w=sum(([0]*a+[1] for a in k),[])+[0]*(size-sum(k)+count(us))
                d=size-len(cs)+2*k.count(0)+count(us)
                assert json.loads(next(got))==w and int(next(got))==dist(w,len(cs))==d
                n+=1
    assert next(got,None) is None
    print(n,"exact clause layouts and distances")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="clause-tests-") as folder:
        run(Path(folder))
