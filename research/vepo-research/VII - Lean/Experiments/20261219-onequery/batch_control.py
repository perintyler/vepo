"""Probe the single rational query against direct small table signatures."""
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
        compile_unit("BatchHistory")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def run(where,build=True):
    with tempfile.TemporaryDirectory(prefix="batch-history-") as folder:
        root,a,c=hist.extracted(Path(folder))
    excerpt=hist.program(root,a,c)
    src="""
import BatchHistory
open Envelope Envelope.Winners
def report (b : Bool) := if b then 1 else 0
""" + excerpt[excerpt.index("def table"):excerpt.index("#eval do")]+"""
#eval do
  for x in [0,2] do
    for n in List.range 81 do
      for i in List.range 16 do
        IO.println (examine x n ((n+i*5)%81))
""" + excerpt[excerpt.index("def native"):]+"""
open Envelope.Batch Envelope.Guarded
def chain : Rules :=
  [mandatory (includeID 0),
   mandatory ⟨fun x => if x=0 then -2 else 1,0⟩,
   ⟨(· == 0),⟨fun x => if x=1 then -2 else 0,1⟩⟩]
def charged (m : Nat) := localQuery [0,1] (chain.map (charge m))
def impossible : Batch.Task := ⟨[],[mandatory enough]⟩
def emptyOK : Batch.Task := ⟨[],[]⟩
def good : Batch.Task := ⟨[0,1],chain⟩
def call (ts : List Batch.Task) := ask localQuery (Batch.compile ts)
#eval [charged 2,charged 4,charged 5,call [],call [impossible],call [emptyOK],
       call [good],call [impossible,good],call [impossible,impossible]]
#eval let b := Batch.compile [good,impossible,good]; [b.cols.length,b.rows.length]
#eval let b := Batch.compile [impossible]; localQuery b.cols (b.rows.map fun f => ⟨f,0⟩)
#eval Batch.run localQuery [] [] [] (table 0) (table 0)
"""
    answers=iter(execute(src.replace("Data.run ","Batch.run Guarded.localQuery "),where,build))
    total=equal=0
    for x in (0,2):
        y=x+1
        words=[[x,x],[y,y],[x,y],[x,x,y],[x,y,y]]
        signatures=[]
        for n in range(81):
            t={x:{},y:{}}
            for i,j in product((x,y),range(2)):
                digit=n//(3**((i%2)*2+j))%3
                if digit:
                    t[i][j]=digit-1
            signatures.append(([hist.best(t,w) for w in words],
                               [j in t[i] for i,j in product((x,y),repeat=2)]))
        for n,i in product(range(81),range(16)):
            expected=signatures[n]==signatures[(n+i*5)%81]
            assert int(next(answers))==expected
            total+=1
            equal+=expected
    native=[int(next(answers)) for _ in range(3)]
    checks=json.loads(next(answers))
    dims=json.loads(next(answers))
    assert native==[1,0,0]
    assert checks==[False,False,True,False,False,True,True,True,False]
    assert dims==[7,7] and list(answers)==["true","true"]
    print("comparisons",total,"equal",equal,"native",native)
    print("guards and selectors",checks,"columns and homogeneous rows",dims)


if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="batch-") as folder:
        run(Path(folder))
