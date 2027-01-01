"""Compare directional support and size laws to finite checks."""
from pathlib import Path
import json
import os
import re
import subprocess
import tempfile
from width_fixture import fixture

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
        compile_unit("WidthSharp")
        compile_unit("WidthDiameter")
        compile_unit("GuardedHistory")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def run(where,build=True):
    with tempfile.TemporaryDirectory(prefix="width-native-") as folder:
        matrix=fixture(Path(folder))
    src="""
import WidthSharp
import WidthDiameter
import GuardedHistory
open Envelope Envelope.Winners Envelope.Width
def table : List (List Nat) := """+str([[z or 0 for z in row] for row in matrix])+"""
def native : Table := fun x j =>
  let p := ((table[x-4]?).getD [])[j]?.getD 0
  if p=0 then none else some p
def subset (d mask : Nat) := (List.range d).filter fun i => mask.testBit i
def compareSets (d : Nat) (xs : Word) (t : Table) :=
  Guarded.run Guarded.localQuery (xs.map fun i => d+1+i)
    (List.range (d+1)) (List.range d) t t
def ring (d : Nat) : Counts.System Nat :=
  enough :: ((List.range d).map fun i =>
    ⟨fun x => (if x=i then 1 else 0) - (if x=(i+1)%d then 1 else 0),0⟩)
#eval do
  for d in [1,2,3,4,5,6] do
    for mask in List.range (2^d) do
      let xs := subset d mask
      IO.println [compareSets d xs (Sharp.allowed d),
        (Counts.solve xs (ring d)).isSome,
        compareSets d (xs++xs) (Sharp.allowed d)]
#eval (List.range 8).map fun m => compareSets 3 (subset 3 m) native
#eval compareSets 3 [0,1] (fun x j => if j=3 then some 0 else native x j)
#eval [Diameter.cutoff 8 3, Diameter.cutoff (rank 8 2) 3, Diameter.cutoff (rank 8 0) 3]
#eval [compareSets 0 [] (Sharp.allowed 0), compareSets 0 [0] (fun _ _ => some 1)]
"""
    answers=iter(execute(src,where,build))
    n=0
    for d in range(1,7):
        for m in range(2**d):
            full=m+1==2**d
            assert json.loads(next(answers))==[not full,full,not full]
            n+=1
    assert json.loads(next(answers))==[True]*7+[False]
    assert next(answers)=="false"
    caps=json.loads(next(answers))
    assert caps==[214990848,36,3]
    assert json.loads(next(answers))==[True,False] and not list(answers)
    print("support masks",n,"duplicate lists and all ties passed")
    print("projected native masks 8, lowered fallback and empty side passed, caps",caps)


if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="width-check-") as folder:
        run(Path(folder))
