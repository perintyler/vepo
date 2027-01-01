"""Check optimal-cut extensions and pair criteria with independent finite families."""
from pathlib import Path
from itertools import product,combinations_with_replacement
import os
import re
import json
import tempfile
import subprocess
from cycle_control import local,source,distance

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
        compile_unit("CutTrace")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def run(where,build=True):
    local()
    src="""
import CutTrace
open CutModel CutModel.Residue
def obs : Observer :=
  .ask 0 id fun b =>
    .ask (if b then 1 else 2) (!·) fun c =>
      .ask 0 (fun a => a && c) fun a => .done a
def traceOf (n : Nat) := Trace.log (fun i => n.testBit i) obs
#eval IO.println ((List.range 8).map fun n => (traceOf n).map Bool.toNat)
def edges : List Arc :=
  [⟨.fixed true,.var 0,1⟩,⟨.var 1,.fixed false,1⟩,⟨.var 2,.fixed false,1⟩,
   ⟨.var 0,.aux 0,1⟩,⟨.aux 0,.var 1,1⟩,⟨.aux 0,.var 2,1⟩,
   ⟨.var 1,.var 0,1⟩,⟨.var 2,.var 0,1⟩,⟨.fixed true,.var 2,1⟩]
def graph (n : Nat) : Net :=
  ⟨-2,edges.zipIdx.filterMap fun (e,i) => if n.testBit i then some e else none⟩
def pins (n : Nat) : Log := (List.range 3).filterMap fun i =>
  match n/(3^i)%3 with
  | 0 => none
  | d => some (.var i,decide (d=2))
def tests := (List.range 27).map pins ++
  [[(.var 0,true),(.var 0,false)],[(.var 1,false),(.var 1,false)],
   [(.fixed false,true)],[(.fixed true,false)],[(.aux 0,true)]]
def reply (es : Flow.Edges) (l : Log) : Int :=
  match query es l with
  | none => -1
  | some (x,h) => (x 0).toNat + 2*(x 1).toNat + 4*(x 2).toNat + 8*(h 0).toNat
#eval do
  for n in List.range 512 do
    let es := remainder (graph n)
    IO.println (tests.map (reply es))
#eval IO.println ((List.range 8).map fun x => tri (fun i => x.testBit i))
"""
    rows=iter(execute(src,where,build))
    traces=json.loads(next(rows))
    bit=lambda x,i:x>>i&1
    tests=[[(i,d-1) for i in range(3) if (d:=n//3**i%3)] for n in range(27)]
    tests += [[(0,1),(0,0)],[(1,0),(1,0)],[(5,1)],[(4,0)],[(3,1)]]
    edges=[(4,0),(1,5),(2,5),(0,3),(3,1),(3,2),(1,0),(2,0),(4,2)]
    def fits(x,t):
        return all(bit(x|16,i)==v for i,v in t)
    def check(ps):
        for t in tests[:27]:
            feasible=any(fits(x,t) for x in ps)
            pairs=all(any(fits(x,u) for x in ps) for u in combinations_with_replacement(t,2))
            if feasible!=pairs:
                return False
        return True
    for n in range(512):
        arcs=[a for i,a in enumerate(edges) if bit(n,i)]
        costs=[sum(bit(x,i)>bit(x,j) for i,j in arcs)-2 for x in range(16,32)]
        winners={x for x,v in enumerate(costs) if v==min(costs)}
        assert check(winners)
        for t,a in zip(tests,json.loads(next(rows)),strict=True):
            options={x for x in winners if fits(x,t)}
            assert a in options if options else a==-1
    print("512 networks and",512*len(tests),"pin logs verified")
    values=json.loads(next(rows))
    assert next(rows,None) is None
    assert values==[sum(distance(source(bit(x,i),bit(x,(i+1)%3)),["// mark\n"]*2)
                        for i in range(3)) for x in range(8)]
    assert not check({x for x,c in enumerate(values) if c==min(values)})
    print("triangle values",values)
    for x,log in enumerate(traces):
        b=bit(x,0)
        c=1-bit(x,1 if b else 2)
        assert log==[b,c,b&c]
    count=0
    for n in range(256):
        f={i for i in range(8) if bit(n,i)}
        closed=all(((x&y)|(y&z)|(x&z)) in f for x,y,z in product(f,repeat=3))
        assert check(f)==(closed and bool(f))
        if check(f):
            def pair(x,i,j):
                return any(all(bit(x,k)==bit(y,k) for k in (i,j)) for y in f)
            assert set(tuple(traces[x]) for x in f)=={
                tuple(traces[x]) for x in range(8) if pair(x,0,1 if bit(x,0) else 2)}
            count+=1
    print("256 visible families,",count,"pair determined")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="cut-key-") as folder:
        run(Path(folder))
