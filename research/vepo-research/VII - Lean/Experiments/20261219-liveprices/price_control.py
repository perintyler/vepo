"""Live-price extrema on a moving column and a Vepo chain."""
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
        compile_unit("PriceSharp")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def run(where,build=True):
    with tempfile.TemporaryDirectory(prefix="live-history-") as folder:
        root,a,c=hist.extracted(Path(folder))
    excerpt=hist.program(root,a,c)
    src="""
import PriceSharp
open Envelope Envelope.Winners Envelope.Prices
def cells (ids : Word) (T : Table) (x : Nat) :=
  (List.range 3).filterMap fun j =>
    if x ∈ Cells.activeInputs Guarded.localQuery T ids (List.range 3) j then
      (T x j).map (fun v => 10*v+j) else none
#eval do
  for b in [false,true] do
    for i in [3,4] do IO.println (cells [3,4] (tight b) i)
#eval Guarded.run Guarded.localQuery [3,4] [0,1,2] [0,1,2] (tight false) (tight true)
#eval Guarded.run Guarded.localQuery [3,4] [0,1,2] [0,1,2] (tight false)
  (Edits.patch (tight false) (tight true) [(3,0)])
""" + excerpt[excerpt.index("def native"):excerpt.index("def compareNative")]+ f"""
def noBase : Table := fun x i => if i={root} then none else native 1 x i
#eval do
  for t in [native 1,noBase,native 2] do
    for x in [{a},{c}] do IO.println (cells [{a},{c}] t x)
"""
    lines=iter(execute(src,where,build))
    tables=[]
    for b in [0,1]:
        data={3:{0:2+b,1:1,2:4},4:{0:3-b,1:4,2:1}}
        tables.append(data)
        for i in [3,4]:
            z=json.loads(next(lines))
            assert z==[10*n+j for j,n in data[i].items()]
    assert next(lines)=="true" and next(lines)=="false"
    def best(t,x,y):
        return hist.best(t,[3]*x+[4]*y)
    checked=0
    for x in range(1,8):
        for y in range(1,8):
            base=best(tables[0],x,y)
            assert base==best(tables[1],x,y)
            for i in range(x+1):
                for j in range(y+1):
                    def faces(t):
                        vals=[i*t[3][k]+j*t[4][k] for k in range(3)]
                        return [[(v,k) for k,v in enumerate(vals) if v==f(vals)] for f in [min,max]]
                    assert faces(tables[0])==faces(tables[1])
                    if x==y and i!=j:
                        m,n=[best(tables[0],p,q)[1] for p,q in [(x+i,y+j),(2*x-i,2*y-j)]]
                        for t in tables:
                            val=lambda k:i*t[3][k]+j*t[4][k]
                            assert val(m)<val(0)<val(n)
                    checked+=1
    native=[json.loads(x) for x in lines]
    assert native[:2]==native[2:4]
    for z in native:
        assert all(k%10!=root for k in z)
    assert native[0]==[a] and sorted(native[1])==[c,10+a]
    assert native[4]==[a] and sorted(native[5])==[c,20+a]
    print("all positive count pairs through 7 and their partial costs",checked)
    print("native active cells before, removed hidden base, raised active",native)


if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="price-check-") as folder:
        run(Path(folder))
