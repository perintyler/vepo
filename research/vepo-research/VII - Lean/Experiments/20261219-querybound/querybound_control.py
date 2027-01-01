"""Query sensitivity of private columns and recovery by signed decoding."""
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
        compile_unit("PrivateOptimum")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def run(where,build=True):
    with tempfile.TemporaryDirectory(prefix="querybound-history-") as folder:
        root,a,c=hist.extracted(Path(folder))
    excerpt=hist.program(root,a,c)
    src="""
import PrivateOptimum
open Envelope Envelope.Winners Envelope.Pricing Envelope.PrivateQuery
def compareAll (t : Table) (ts : Word) : Oracle := fun w =>
  let ks := ts.filter (fun j => w.all (fun x => (t x j).isSome))
  ks.foldl (fun p j => if total t w j < p.2 then (j,total t w j) else p) (99,1000000)
def hidden (m a : Nat) : Table := fun x i =>
  if 0<i && i≤m && (x=0 || x=i) then some (fee a i x) else none
#eval do
  for m in List.range' 2 6 do
    for a in List.range (m+1) do
      let oracle := compareAll (hidden m a) (labels m)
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
    for m in range(2,8):
        models=[]
        for alt in range(m+1):
            t={0:{j:3 if j==alt else 2 for j in range(1,m+1)}}
            t.update({i:{i:1 if alt==i else 2} for i in range(1,m+1)})
            models.append(t)
            assert all(hist.best(t,[0,i])==(4,i) for i in range(1,m+1))
            assert json.loads(next(lines))==[m,3*m]
            actual=json.loads(next(lines))
            assert actual==[i for i in range(1,m+1) if i!=alt]
        hit=set()
        for n in [2,3]:
            for w in product(range(m+1),repeat=n):
                base=hist.best(models[0],w)
                moved=[i for i in range(1,m+1) if hist.best(models[i],w)!=base]
                assert not moved or moved==[base[1]]
                hit.update(moved)
                tests+=1
        assert hit==set(range(1,m+1))
    assert int(next(lines))==2 and json.loads(next(lines))==[c] and not list(lines)
    print("words",tests,"all alternatives covered at m=2..7")
    print("common cache, exact m decoder queries, and chain singleton passed")


if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="querybound-check-") as folder:
        run(Path(folder))
