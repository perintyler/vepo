"""Independent LF alignment and unscaled representation checks."""
from pathlib import Path
from itertools import product
from difflib import SequenceMatcher
import os
import re
import json
import tempfile
import subprocess
from cycle_control import distance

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
        compile_unit("RecordDirect")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def run(where,build=True):
    src="""
import RecordDirect
open CutModel CutModel.Records
def code : Target → Nat
  | .marker => 0
  | .reverse => 1
  | .left => 2
def doc (d : Doc) := [d.i,d.j,code d.t]
def file (i j n : Nat) : File :=
  ⟨i,j,fun a b => ((n/(3^(2*a.toNat+b.toNat))%3 : Nat) : Int)-1⟩
def check (fs : List File) := do
  match Parity.create fs with
  | none => IO.println "[]"
  | some (ds,c) => IO.println ([[c]]++ds.map fun d => (doc d).map Int.ofNat)
#eval do
  for n in List.range 81 do
    check [file 0 1 n]
    check [file 0 0 n]
    check [file 1 0 n,file 0 1 n]
    check [file 0 1 n,file 0 2 n]
  for n in List.range 256 do
    let z := fun i j k => File.mk i j (fun x y =>
      if n.testBit (k+2*x.toNat+y.toNat) then 1 else 0)
    check [z 0 1 0,z 1 0 4]
"""
    rows=iter(execute(src,where,build))
    read=lambda:json.loads(next(rows))
    a,b,c,d,g,m=[(s+"\n").encode() for s in
        ("// left","// right","pub fn left() {}","pub fn right() {}","// gap","// mark")]
    def text(x,y):
        return ([c,m,m] if x else [a])+[g]+([d,m,m] if y else [b])
    assert SequenceMatcher(None,text(0,0),text(1,1)).get_opcodes()==[
        ("replace",0,1,0,3),("equal",1,2,3,4),("replace",2,3,4,7)]
    rates=[]
    for target in ([m],[b,c],[c,m,m]):
        table=[distance(text(x,y),target) for x,y in product(range(2),repeat=2)]
        rates.append(table)
    print("LF targets",rates)
    def price(ds,x):
        return sum(rates[t][2*x(i)+x(j)] for i,j,t in ds)
    cases=[]
    for n in range(81):
        t=[n//3**i%3-1 for i in range(4)]
        cases.extend([[(0,1,t)],[(0,0,t)],[(1,0,t),(0,1,t)],[(0,1,t),(0,2,t)]])
    for n in range(256):
        cases.append([(i,1-i,[n>>(4*i+d)&1 for d in range(4)]) for i in [0,1]])
    success=0
    for fs in cases:
        result=read()
        vals=[sum(t[2*(x>>i&1)+(x>>j&1)] for i,j,t in fs) for x in range(8)]
        assert bool(result)==(len({x%2 for x in vals})==1)
        if result:
            success+=1
            (c,),*ds=result
            for x,v in enumerate(vals):
                assert price(ds,lambda i:x>>i&1)==v+c
    assert next(rows,None) is None
    print(len(cases),"lists",success,"unscaled representations")
if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="record-parity-") as folder:
        run(Path(folder))
