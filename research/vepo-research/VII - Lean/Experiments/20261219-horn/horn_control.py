"""Check Lean's support algorithm against direct enumeration and stored Vepo parents."""
from ast import literal_eval
from contextlib import redirect_stdout
from io import StringIO
from itertools import combinations_with_replacement, product
from pathlib import Path
import json
import os
import re
import subprocess
import tempfile
from twostep_fixture import fixture

def execute(source,where,build):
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
        compile_unit("HornData")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[:1000],result.stderr)
    return [json.loads(line) for line in result.stdout.splitlines()]




def native():
    out=StringIO()
    with tempfile.TemporaryDirectory(prefix="horn-parents-") as folder, redirect_stdout(out):
        fixture(Path(folder))
    matrices=[]
    for line in out.getvalue().splitlines():
        if line.startswith(("BFS", "boundary", "Composed", "vepo ")):
            print(line)
        if line.startswith("BFS"):
            m=literal_eval(line.split(" ",2)[2])
            matrices.append([[k or 0 for k in row] for row in m])
    assert len(matrices)==2
    return matrices


def program(matrices):
    return """
import HornData
open Envelope Envelope.Winners
def showResult : Option (Option Word) → Word
  | none => [999]
  | some none => []
  | some (some w) => w
def small (n : Nat) : Table := fun x i =>
  if x=i then some 0 else if i≥2 then none else
    match n / (3^((x-2)*2+i)) % 3 with
    | 0 => none
    | v => some v
def trySmall (d n m : Nat) :=
  let ids := (List.range d).map (· + 2)
  let cols := List.range (d+2)
  showResult (Support.run ids cols cols (small n) (small m))
#eval do
  for n in List.range 81 do
    for m in List.range 81 do
      IO.println (trySmall 2 n m)
  for n in List.range 729 do
    for m in [0,123,728] do
      IO.println (trySmall 3 n m)
def mat (start : Nat) (matrix : List Word) : Table := fun x i =>
  if x=i then some 0 else
    match ((matrix[x-start]?).getD [])[i]? with
    | some 0 => none
    | other => other
def chainA : Table := mat 4 [[2],[2],[2],[2]]
def chainB : Table := mat 4 [[0,1],[0,2,1],[0,2,2,1],[0,2,2,2]]
#eval [4,5,6,7].filter (Support.test chainA chainB [1,2,3] 0 [4,5,6,7])
#eval Support.core chainA chainB [4,5,6,7] [1,2,3] 0
def outside : Table := mat 3 [[1,3,2],[3,1,2]]
#eval Support.core outside outside [3,4] [0,1] 2
#eval showResult (Support.run [3,4] [0,1,2,3,4] [0,1,3,4] outside outside)
def projection (m : List (List Word)) :=
  let cols := List.range 9
  let ids := [5,6,7,8]
  showResult (Support.run ids cols cols (mat 5 (m[0]?.getD [])) (mat 5 (m[1]?.getD [])))
#eval projection """+str(matrices)+"\n"


def best(t,w):
    shared=set.intersection(*(set(t[x]) for x in w))
    return min(((sum(t[x][i] for x in w),i) for i in shared),default=None)


def run(where,build=True):
    matrices=native()
    answers=iter(execute(program(matrices),where,build))
    checks=hits=0
    for d in (2,3):
        ids=list(range(2,d+2))
        limit=d+d*d//4
        words=[w for k in range(2,limit+1) for w in combinations_with_replacement(ids,k)]
        cases=[]
        for n in range(3**(2*d)):
            t={x:{x:0} for x in ids}
            for x,i in product(ids,range(2)):
                v=n//3**((x-2)*2+i)%3
                if v:
                    t[x][i]=v
            cases.append((t,[best(t,w) for w in words]))
        bs=cases if d==2 else [cases[k] for k in [0,123,728]]
        for (t,key),(u,other) in product(cases,bs):
            w=next(answers)
            checks+=1
            assert (key==other)==(not w)
            if w:
                hits+=1
                assert 2<=len(w)<=limit and set(w)<=set(ids)
                assert best(t,w)!=best(u,w)
    print("checked",checks,"counterexamples",hits)
    rest=list(answers)
    print("first, stable, invalid core, rejected, projected native",rest)
    assert rest[:4]==[[5,6,7],[7],[3,4],[999]]
    assert sorted(rest[4])==[5,6,7,7,7,8,8,8]


if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="horn-replay-") as folder:
        run(Path(folder))

