"""Check the fixed policy embedding and failure conventions independently."""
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
        compile_unit("StopUpper")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def run(where,build=True):
    src="""import StopUpper
open Occupancy.Marginal.Stop
def emit (p : List Nat → Option (List Nat)) (l : List Nat) := do
  let (r,k) := run p [] l
  IO.println (k,(r.getD []).foldl (fun v x => 10*v+x) 0)
#eval do
  for i in List.range 6 do
    for k in List.range 6 do
      emit (fixed k id) (List.range' 1 i)
    emit (fun _ => none) (List.range' 1 i)
  for b in [0,17,49,500] do
    let a := run (policy 64 b ()) [] (List.replicate 3073 (true,0,4))
    IO.println (a.2,(a.1.getD (0,0)))
"""
    rows=execute(src,where,build)
    expected=[]
    for i in range(6):
        for k in range(6):
            value=int("012345"[:k+1]) if i>=k else 0
            expected.append(str((min(i,k),value)))
        expected.append(str((i,0)))
    for b in [0,17,49,500]:
        n=48*min(64,63**b//60**b)
        expected.append(str((n,(64*n*60**b,n))))
    assert rows==expected,[(x[:80],y[:80]) for x,y in zip(rows,expected) if x!=y][:3]
    print("fixed and unresolved",42,"policy",4)

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="random-cost-") as folder:
        run(Path(folder))
