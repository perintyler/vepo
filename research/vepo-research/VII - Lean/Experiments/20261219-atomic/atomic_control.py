"""Atomic changes in the three-target family and chain projections."""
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
        compile_unit("AtomicLock")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def run(where,build=True):
    with tempfile.TemporaryDirectory(prefix="atomic-history-") as folder:
        root,a,c=hist.extracted(Path(folder))
    excerpt=hist.program(root,a,c)
    src="""
import AtomicLock
open Envelope Envelope.Winners Envelope.Atomic Envelope.Edits
#eval do
  for d in List.range' 2 7 do
    let ids := List.range' 3 d
    let ds := ids ++ ids
    IO.println ([width ds, hamming ds trio (star false) (star true)] ++
      [false,true].flatMap fun b => ids.flatMap fun i =>
        trio.map fun j => (star b i j).getD 100)
#eval Guarded.run Guarded.localQuery [3,4] trio trio (star false) (star true)
#eval Guarded.run Guarded.localQuery [3,4] trio trio (star false)
  (patch (star false) (star true) [(3,0)])
""" + excerpt[excerpt.index("def native"):excerpt.index("def compareNative")]+ f"""
def noBase : Table := fun x i => if i={root} then none else native 1 x i
#eval do
  for u in [noBase,native 2] do
    for i in [0,1,2] do
      let v := Atomic.select (native 1) u [i]
      IO.println [hamming [{a},{c}] trio (native 1) v,
        (Guarded.run Guarded.localQuery [{a},{c}] trio trio (native 1) v).toNat]
"""
    answers=iter(execute(src,where,build))
    success=blocked=0
    for d in range(2,9):
        width,dist,*costs=json.loads(next(answers))
        assert width==dist==d
        assert costs==[3,1,5]+[3,5,1]*(d-1)+[2,1,5]+[4,5,1]*(d-1)
        for mask in range(2**d):
            data={i:{j:costs[3*(i+d*((mask>>i)&1))+j] for j in range(3)} for i in range(d)}
            ok=all(hist.best(data,[0,i])==(6,0) for i in range(1,d))
            assert ok==(mask in (0,2**d-1))
            success+=ok
            blocked+=not ok
    assert next(answers)=="true" and next(answers)=="false"
    rows=[json.loads(x) for x in answers]
    assert rows==[[2,1] if i==root else [0,1] for i in range(3)]+[
                 [1,0] if i==a else [0,1] for i in range(3)]
    print("d=2..8, endpoints",success,"proper submoves blocked by pair answers",blocked)
    print("chain projections on hidden deletion and active change",rows)


if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="atomic-check-") as folder:
        run(Path(folder))
