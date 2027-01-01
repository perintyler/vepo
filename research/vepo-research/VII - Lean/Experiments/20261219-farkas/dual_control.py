"""Check both certificates independently and inject incorrect receipts."""
from itertools import product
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
        compile_unit("HistoryReceipt")
        compile_unit("DualSharp")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def run(where,build=True):
    with tempfile.TemporaryDirectory(prefix="receipt-history-") as folder:
        root,a,c=hist.extracted(Path(folder))
    excerpt=hist.program(root,a,c)
    src="""
import HistoryReceipt
import DualSharp
open Envelope Envelope.Winners Counts
def cell (n i j : Nat) := ((n / 3^(i*2+j) % 3 : Nat) : Int) - 1
def problem2 (n : Nat) : System Nat :=
  [0,1].map fun i => ⟨cell n i,n/3^(4+i)%3⟩
def evidence (n : Nat) (b : Bool) : Word :=
  let ps := problem2 n
  match Dual.find [0,1] ps b with
  | none => []
  | some ys => (if Dual.check [0,1] ps b ys then 1 else 0)::ys
#eval do
  for n in List.range 729 do
    IO.println [evidence n true,evidence n false]
def tight (n : Nat) :=
  Dual.verify (Dual.Sharp.family (List.range n)) (List.replicate (n+1) 1)
    (Dual.dual (List.range n))
#eval (List.range 9).all tight
#eval Dual.verify (Dual.Sharp.family (List.range 4)) [1,1,1,0,1] (Dual.dual (List.range 4))
""" + excerpt[excerpt.index("def native"):excerpt.index("def compareNative")]+ f"""
def original := Receipt.input [{a},{c}] [0,1,2] [0,1,2] (native 1) (native 1)
def moved := Receipt.input [{a},{c}] [{a}] [{a}] (native 1) (native 2)
def removed := Receipt.input [{a},{c}] [0,1,2] [{root},{c}] (native 1) (native 1)
def sameWitness : Word := 1 :: ((List.range 6).flatMap fun i =>
  (List.range 7).map fun j => if j = (i%3)+4 then 1 else 0)
#eval [Receipt.verify original true sameWitness,
       Receipt.verify original true (0::sameWitness.tail),
       Receipt.verify original false sameWitness]
#eval [Receipt.verify moved false [1,0,2],Receipt.verify moved false [1,2,0],
       Receipt.verify moved false [],Receipt.verify moved true sameWitness]
#eval [Receipt.verify removed false [],Receipt.verify removed true [],
       Receipt.verify removed false [1]]
#eval Receipt.find moved false
"""
    answers=iter(execute(src,where,build))
    feasible=0
    for n in range(729):
        a,b,c,d=[(n//(3**j))%3 - 1 for j in range(4)]
        u,v=[(n//(3**j))%3 for j in (4,5)]
        sat=lambda x,y: a*x+b*y>=u and c*x+d*y>=v
        bad=lambda i,j: i*a+j*c<=0 and i*b+j*d<=0 and u*i+v*j>0
        yes,no=json.loads(next(answers))
        expected=any(sat(*w) for w in product(range(9),repeat=2))
        assert bool(yes)==expected and bool(no)!=expected
        assert (yes or no)[0]==1 and len(yes or no)==3
        assert sat(*yes[1:]) if yes else bad(*no[1:])
        feasible+=expected
    assert next(answers)=="true" and next(answers)=="false"
    tests=[json.loads(next(answers)) for _ in range(3)]
    assert tests==[[True,False,False],[True,False,False,False],[True,False,False]],tests
    found=next(answers)
    assert found.startswith("some ") and not list(answers)
    print("linear systems",729,"feasible",feasible,"infeasible",729-feasible)
    print("native certificates, adversarial edits and finder",tests,found)


if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="farkas-") as folder:
        run(Path(folder))
