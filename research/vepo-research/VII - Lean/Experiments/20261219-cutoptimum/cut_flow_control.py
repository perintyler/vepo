"""Compare the residual solver and switched-cut optimizer to all tiny assignments."""
from pathlib import Path
from itertools import combinations,product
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
        compile_unit("CutWeights")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def run(where,build=True):
    local()
    src="""
import CutWeights
open CutModel
def bits (x : Nat) : Bits := fun i => x.testBit i
def mask (s : Bits) : Nat := ((List.range 4).filter s).foldl (fun a i => a+2^i) 0
def pins : List Pin := [.fixed true,.var 0,.aux 0,.fixed false]
def directed := pins.flatMap fun p => (pins.filter (· != p)).map fun q => Arc.mk p q 1
def ucase (n : Nat) : List Arc := directed.zipIdx.filterMap fun (e,i) =>
  if n.testBit i then some e else none
def charges (es : List Arc) : List Int := (List.range 4).map fun i =>
  cost (bits i) (bits (i/2)) es
def solution (es : List Arc) : List Int :=
  let r := Flow.solve es
  [(r.steps : Int),(r.x 0).toNat,(r.h 0).toNat] ++ charges r.rest
def forced : List Arc :=
  [⟨.fixed true,.var 0,1⟩,⟨.var 0,.aux 0,1⟩,⟨.aux 0,.fixed false,1⟩,
   ⟨.fixed true,.aux 0,1⟩,⟨.var 0,.fixed false,1⟩]
def more := forced ++ [⟨.fixed true,.var 0,1⟩,⟨.fixed false,.fixed true,5⟩,
   ⟨.fixed true,.fixed true,2⟩,⟨.aux 0,.var 0,0⟩,⟨.var 0,.fixed false,3⟩]
def one (es : List Arc) := match Flow.search Flow.start es with
  | .close _ _ => []
  | .push _ fs => charges fs
#eval do
  for n in List.range 4096 do
    IO.println (solution (ucase n))
  for es in [forced,more] do
    IO.println (one es)
    IO.println (solution es)
def edge (n : Nat) : List File :=
  ([(0,1),(0,2),(0,3),(1,2),(1,3),(2,3)] : List Pair).zipIdx.filterMap fun (p,i) =>
    match n/(3^(5-i))%3 with
    | 0 => none
    | 1 => some (line p)
    | _ => some ⟨p.2,p.1,fun a b => if a=b then 3 else 5⟩

def mixed : List File :=
  [⟨1,0,fun a b => if a then (if b then -9 else 5) else (if b then -3 else 0)⟩,
   ⟨3,3,fun a _ => if a then 3 else -6⟩,line (0,1),line (2,1),line (0,2)]
def answer (fs : List File) (D : SetList) : List Int :=
  match optimize fs D with
  | none => []
  | some x => [(mask x : Int),price fs x]
#eval do
  for fs in (List.range 729).map edge ++ [mixed,layout triangle] do
    IO.println ([[],[0],[1,1],[0,1]].map (answer fs))
def countStep (p : Table) : List Int :=
  match prepare [⟨0,1,p⟩] with
  | none => []
  | some (_,g) => [g.offset,(Flow.solve g.arcs).steps]
#eval do
  for w in [0,1,2,8,32] do
    IO.println [countStep (fun x y => if x && !y then w else 0),
                countStep (fun x y => if x=y then 0 else w)]

"""
    rows=iter(execute(src,where,build))
    read=lambda:json.loads(next(rows))
    def prices(es):
        return [sum(w for i,j,w in es if s[i] and not s[j])
                for s in [(1,x&1,x>>1,0) for x in range(4)]]
    def compare(es):
        k,x,y,*rest=read()
        vals=prices(es)
        assert k==min(vals)==vals[x+2*y]
        assert vals==[r+k for r in rest]
    es=[(i,j,1) for i in range(4) for j in range(4) if i!=j]
    for n in range(4096):
        compare([e for i,e in enumerate(es) if (n>>i)&1])
    forced=[(0,1,1),(1,2,1),(2,3,1),(0,2,1),(1,3,1)]
    for es in [forced,forced+[(0,1,1),(3,0,5),(0,0,2),(2,1,0),(1,3,3)]]:
        assert read()==[x-1 for x in prices(es)]
        compare(es)
    print("4096 unit networks, reverse and parallel controls matched")
    pairs=list(combinations(range(4),2))
    eq=[5,3,3,5]
    tables=[[(i,j,eq if t==1 else [3,5,5,3]) for (i,j),t in zip(pairs,signs) if t]
            for signs in product(range(3),repeat=6)]
    tables += [[(1,0,[0,-3,5,-9]),(3,3,[-6,-6,3,3]),(0,1,eq),(2,1,eq),(0,2,eq)],
               [(0,1,eq),(1,2,eq),(2,0,eq)]]
    ok=0
    bit=lambda x,i:x>>i&1
    for fs in tables:
        vals=[sum(t[2*bit(x,i)+bit(x,j)] for i,j,t in fs) for x in range(16)]
        for ans,d in zip(read(),[0,1,2,3],strict=True):
            u=[vals[x&~d] for x in range(16)]
            can=any(all(u[s]+u[s^(1<<i)^(1<<j)]<=u[s^(1<<i)]+u[s^(1<<j)] for i,j in pairs)
                    for s in range(16))
            assert bool(ans)==can
            if ans:
                x,v=ans
                assert vals[x]==v==min(vals)
                ok+=1
    assert v==11==sum(distance(source(bit(x,i),bit(x,j)),["// mark\n"]*2) for i,j,t in fs)
    print("optimizer",ok,"successes in",len(tables)*4,"cases, triangle optimum",v)
    for w in [0,1,2,8,32]:
        got=read()
        assert got==[[0,0],[-w,w]],got
    print("directed crossing versus disagreement, weights 0,1,2,8,32 passed")
    assert next(rows,None) is None

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="cut-flow-") as folder:
        run(Path(folder))
