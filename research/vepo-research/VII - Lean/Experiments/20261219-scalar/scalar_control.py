"""Equal total functions with distinct minimizer sets."""
from pathlib import Path
import os
import json
import re
import subprocess
import tempfile
import history_control as hist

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
        compile_unit("ScalarOptimum")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def run(where,build=True):
    with tempfile.TemporaryDirectory(prefix="scalar-history-") as folder:
        root,a,c=hist.extracted(Path(folder))
    excerpt=hist.program(root,a,c)
    src="""
import ScalarOptimum
open Envelope Envelope.Winners Envelope.Pricing Envelope.Scalar
def compareAll (t : Table) (ts : Word) : Oracle := fun w =>
  let ks := ts.filter (fun j => w.all (fun x => (t x j).isSome))
  ks.foldl (fun p j => if total t w j < p.2 then (j,total t w j) else p) (99,1000000)
def hidden (m a : Nat) : Table := fun x i =>
  if i=A m || i=B m || (0<i && i≤m && (x=0 || x=i)) then some (fee m a x i) else none
#eval do
  for m in List.range' 1 6 do
    for a in List.range (m+1) do
      let oracle := compareAll (hidden m a) (List.range' 1 (m+2))
      IO.println [ (queries (saved m) [0] [0] []).length,
        (queries (saved m) [0] [0] []).map List.length |>.sum]
      IO.println ((report oracle (saved m) [0] [0] []).map Prod.fst)
""" + excerpt[excerpt.index("def native"):excerpt.index("def compareNative")]+f"""
#eval do
  let t := native 1
  let xs := bank Guarded.localQuery t [{a},{c}] [0,1,2]
  IO.println ((queries xs [{c}] [{c}] []).length)
  IO.println ((report (compareAll t [0,1,2]) xs [{c}] [{c}] []).map Prod.fst)
"""
    from itertools import product
    lines=iter(execute(src,where,build))
    tests=0
    for m in range(1,7):
        models=[]
        ys=list(range(1,m+2))
        for alt in range(m+1):
            t={0:{m+1:0,m+2:2},**{x:{m+1:2,m+2:0} for x in ys}}
            for i in range(1,m+1):
                t[0][i]=int(i==alt)
                t[i][i]=2-int(i==alt)
                assert hist.best(t,[0,i])==(2,i)
            assert hist.best(t,[0]*(m+2)+ys)==(2*(m+1),m+1)
            assert hist.best(t,[0]+ys)==(2,m+2)
            models.append(t)
            jobs,length=json.loads(next(lines))
            assert jobs==m+2 and length==3*m+(2*m+4)+(m+3)
            assert sorted(json.loads(next(lines)))==[i for i in range(1,m+2) if i!=alt]
        hit=set()
        for n in [2,3]:
            for w in product(range(m+2),repeat=n):
                answers=[hist.best(t,w) for t in models]
                assert all(p==2*min(w.count(0),n-w.count(0)) for p,i in answers)
                moved=[i for i,ans in enumerate(answers) if ans!=answers[0]]
                assert not moved or moved==[answers[0][1]]
                hit.update(moved)
                tests+=1
        assert hit==set(range(1,m+1))
    assert int(next(lines))==2 and json.loads(next(lines))==[c] and not list(lines)
    print("words",tests,"scalar scores identical, all alternatives exposed m=1..6")
    print("global seeds, signed ties, chain singleton passed")


if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="scalar-check-") as folder:
        run(Path(folder))
