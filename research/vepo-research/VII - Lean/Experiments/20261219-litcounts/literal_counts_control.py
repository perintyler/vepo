"""Check literal decisions on sparse table pairs, count witnesses and a disposable chain."""
from itertools import product
from pathlib import Path
from history_control import extracted
import os
import tempfile
import subprocess
import re
import json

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
        compile_unit("RayData")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def evalrow(key,old,fresh):
    fees=[]
    a,b=key%4,key//4
    if a:
        fees.append(((a-1)*(old+fresh),0))
    if b or not old:
        fees.append(((b-1)*old,1))
    return min(fees,default=(None,None))[1]

def run(where,build=True):
    with tempfile.TemporaryDirectory(prefix="literal-chain-") as folder:
        root,a,c=extracted(Path(folder))
    source="""import RayData
open Envelope Envelope.LiteralTest.Rays.Decide Envelope.Winners
def fee (n : Nat) := if n=0 then none else some (n-1)
def col (k : Nat) : Table := fun _ j => fee (if j=0 then k%4 else k/4)
def side (i j : Nat) :=
  let trim' := fun k => trim [1] [0,1] (col k)
  match seek (trim' i) (trim' j) [1] [0,1] 2 with
  | none => []
  | some (c,ys) => c::ys
#eval do
  for i in List.range 16 do
    for j in List.range 16 do
      IO.println [[if run [1] [0,1] (col i) (col j) then 1 else 0],side i j,side j i]
def orig : Table := fun _ i =>
  if i=CID then some 0 else if i=AID then some 1 else some 2
def removed : Table := fun x i => if i=RID then none else orig x i
def changed : Table := fun x i => if i=CID then none else orig x i
#eval [run [CID] [0,1,2] orig removed,run [CID] [0,1,2] orig changed,
       run [] [] orig changed,run [1] [0,1] (col 0) (col 0)]
""".replace("RID",str(root)).replace("CID",str(c)).replace("AID",str(a))
    lines=execute(source,where,build)
    print("hidden root, missing self, empty, absent",lines[-1])
    assert json.loads(lines[-1])==[True,False,True,True]
    good=certs=0
    for (i,j),row in zip(product(range(16),repeat=2),lines[:-1],strict=True):
        [value],l,r=json.loads(row)
        holds=all(evalrow(i,o,f)==evalrow(j,o,f)
                  for o,f in product(range(8),repeat=2) if o+f>=2)
        assert bool(value)==holds,(i,j,row)
        good+=value
        for u,v,answer in [(i,j,l),(j,i,r)]:
            if answer:
                winner,old,ticks,*pairs=answer
                fresh=sum(pairs)
                assert old and old+fresh>=2 and (not ticks or pairs[-1])
                assert winner==evalrow(u,old,fresh)!=evalrow(v,old,fresh)
                certs+=1
            else:
                assert all(evalrow(u,o,f) in (None,evalrow(v,o,f))
                           for o,f in product(range(1,8),range(8)) if o+f>=2)
    print("256 ordered pairs",good,"equivalent",certs,"certificates")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="literal-check-") as folder:
        run(Path(folder))
