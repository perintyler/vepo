"""Independent LF alignment and universal table checks."""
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
        compile_unit("RecordSharp")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def run(where,build=True):
    src="""
import RecordSharp
open CutModel CutModel.Records
def code : Target → Nat
  | .marker => 0
  | .reverse => 1
  | .left => 2
def doc (d : Doc) := [d.i,d.j,code d.t]
def raw (n : Nat) (loop : Bool) : List File :=
  [⟨0,if loop then 0 else 1,fun a b => ((n/(3^(2*a.toNat+b.toNat))%3 : Nat) : Int)-1⟩]
def send (fs : List File) := do
  IO.println (offset fs)
  IO.println ((Records.compile fs).map doc)
#eval do
  for t in [Target.marker,.reverse,.left] do
    IO.println ((List.range 4).map fun n => rate t (Nat.testBit n 1) (Nat.testBit n 0))
  for n in List.range 81 do
    send (raw n false)
    send (raw n true)
  for k in List.range 3 do
    send (Selector.files k)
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
        assert table==read()
        rates.append(table)
    print("LF targets",rates)
    def price(ds,x):
        return sum(rates[t][2*x(i)+x(j)] for i,j,t in ds)
    for n in range(81):
        for loop in [False,True]:
            shift,ds=read(),read()
            for x,y in product(range(2),repeat=2):
                at=lambda i:(x,y)[i]
                p=n//3**(2*x+(x if loop else y))%3-1
                assert price(ds,at)==shift+2*p
    print("162 signed ordinary and diagonal tables")
    count=0
    for k in range(3):
        shift,ds=read(),read()
        n=2**k
        def check(s,z):
            def at(i):
                if i<k:
                    return s>>i&1
                if i<k+2*n:
                    return z>>(i-k)&1
                j,r=divmod(i-k-2*n,2)
                return (int((z>>(2*j))&3==3) if r==0 else 0) if j==s else r
            value=price(ds,at)
            assert value==shift-2*int(((z>>(2*s))&3)!=1)
        for s in range(n):
            for z in range(4**n):
                check(s,z)
                count+=1
        print("k",k,"documents",len(ds),"offset",shift)
    assert next(rows,None) is None
    print(count,"lifted assignments matched exact record totals")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="line-basis-") as folder:
        run(Path(folder))
