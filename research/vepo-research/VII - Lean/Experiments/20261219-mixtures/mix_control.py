"""Check nearest upward rounding and compare to direct lexical winners."""
from itertools import product
from pathlib import Path
import os
from math import gcd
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
        compile_unit("MixZero")
        compile_unit("MixTie")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def run(where,build=True):
    with tempfile.TemporaryDirectory(prefix="mix-history-") as folder:
        root,a,c=hist.extracted(Path(folder))
    excerpt=hist.program(root,a,c)
    src="""
import MixZero
import MixTie
open Envelope Envelope.Winners Envelope.Mixture
def table (i : Nat) : Table := fun x j =>
  if j=0 then some (if x=3 then i else 8-i)
  else if j=1 then some (if x=3 then 1 else 7)
  else if j=2 then some (if x=3 then 7 else 1)
  else none
def numeric (x : Bool) : Nat := if x then 1 else 0
def decidePair (i j p q : Nat) :=
  let a := table i
  let b := table j
  let d := blend p q a b
  let f := Guarded.localQuery
  [stepSize f a b [3,4] [0,1,2],
   numeric (test f a b [3,4] [0,1,2] p q),
   (d 3 0).getD 0,(d 4 0).getD 0,
   numeric (Guarded.run f [3,4] [0,1,2] [0,1,2] a d)]
#eval do
  for i in [2,3,4,5,6] do
    for j in [2,3,4,5,6] do
      for d in List.range 9 do
        for p in List.range (d+1) do
          if Nat.gcd p (d-p) = 1 then
            IO.println (decidePair i j p (d-p))
""" + excerpt[excerpt.index("def native"):excerpt.index("def compareNative")]+ f"""
def edit (remove : Bool) : Table := fun x j =>
  if j={root} then (if remove then none else (native 1 x j).map Nat.succ)
  else native 1 x j
#eval do
  for b in [false,true] do
    let xs := [{a},{c}]
    let ts := [0,1,2]
    let g := edit b
    let f := Guarded.localQuery
    let h := blend 1 1 (native 1) g
    IO.println [stepSize f (native 1) g xs ts,
      numeric (Guarded.run f xs ts ts (native 1) g),
      numeric (Guarded.run f xs ts ts (native 1) h),
      (h {c} {root}).getD 0]
"""
    answers=iter(execute(src,where,build))
    total=accepted=0
    for i in range(2,7):
        for j in range(2,7):
            for d in range(1,9):
                for p in range(d+1):
                    q=d-p
                    if gcd(p,q)!=1:
                        continue
                    delta=abs(i-j)
                    x=(p*i+q*j+d-1)//d
                    y=(p*(8-i)+q*(8-j)+d-1)//d
                    winner=min((x+y,0),(8,1),(8,2))
                    ok=winner==(8,0)
                    assert ok==(delta%d==0)
                    assert json.loads(next(answers))==[delta,ok,x,y,ok]
                    total+=1
                    accepted+=ok
    checks=[json.loads(t) for t in answers]
    assert checks==[[0,1,1,3],[0,1,1,0]],checks
    print("pairs and reduced weights",total,"accepted",accepted,"blocked",total-accepted)
    print("dominated older base, raised or absent",checks)


if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="mix-") as folder:
        run(Path(folder))
