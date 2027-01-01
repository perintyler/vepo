"""Single-input exhaustive rank capping, balanced tie and chain controls."""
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
        compile_unit("CapTie")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def run(where,build=True):
    with tempfile.TemporaryDirectory(prefix="cap-history-") as folder:
        root,a,c=hist.extracted(Path(folder))
    excerpt=hist.program(root,a,c)
    src="""
import CapTie
open Envelope Envelope.Winners Envelope.Capping
def checkRow (t v : Table) := Guarded.run Guarded.localQuery [3] [0,1] [0,1] t v
def code (n : Nat) : Table := fun _ j =>
  match (n / 4^j) % 4 with
  | 0 => none
  | k => some (k-1)
#eval do
  for i in List.range 16 do
    for p in List.range 3 do
      for q in List.range 3 do
        let u := clip (fun _ j => if j=0 then p else q) (code i)
        IO.println [(u 3 0).getD 9,(u 3 1).getD 9,(checkRow (code i) u).toNat]
  for b in List.range 6 do
    IO.println [(checkRow (lone b false) (lone b true)).toNat,
      (checkRow (lone b false) (cap b (lone b true))).toNat]
""" + excerpt[excerpt.index("def tie"):excerpt.index("def slide")]+"""
#eval do
  for b in List.range 7 do
    IO.println ((Guarded.run Guarded.localQuery [3,4] [0,1,2] [0,1,2]
      (tie 3 3) (cap b (tie 2 4))).toNat)
""" + excerpt[excerpt.index("def native"):excerpt.index("def compareNative")]+ f"""
def high : Table := fun i j => if j={root} then some 99999 else native 1 i j
#eval do
  for b in [0,2,3] do
    IO.println ((Guarded.run Guarded.localQuery [{a},{c}] [0,1,2] [0,1,2]
      (native 1) (cap b high)).toNat)
"""
    answers=iter(execute(src,where,build))
    safe=also=bad=0
    for i in range(16):
        costs=[(i//4**j)%4-1 for j in range(2)]
        old=min(((n,j) for j,n in enumerate(costs) if n>=0),default=None)
        for p in range(3):
            for q in range(3):
                x,y,ok=json.loads(next(answers))
                assert [x,y]==[min(v,b) if v>=0 else 9 for v,b in zip(costs,[p,q])]
                expected=min(((n,j) for j,n in enumerate([x,y]) if n<9),default=None)
                assert ok==(old==expected)
                if old is None or (p,0)>=old and (q,1)>=old:
                    assert ok
                    safe+=1
                elif ok:
                    also+=1
                else:
                    bad+=1
    assert [json.loads(next(answers)) for _ in range(6)]==[[1,0]]*6
    assert [int(next(answers)) for _ in range(7)]==[0]*5+[1]*2
    native=[int(v) for v in answers]
    assert native==[0,1,1]
    print("rank guarded",safe,"outside but equal",also,"changed",bad)
    print("lexical theft 0..5, balanced tie 0..6, chain 0/2/3",native)


if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="cap-check-") as folder:
        run(Path(folder))
