"""Signed minima among marked targets and a dominated chain ancestor."""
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
        compile_unit("SignedLimits")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def run(where,build=True):
    with tempfile.TemporaryDirectory(prefix="signed-history-") as folder:
        root,a,c=hist.extracted(Path(folder))
    excerpt=hist.program(root,a,c)
    src="""
import SignedLimits
import PriceSharp
open Envelope Envelope.Winners Envelope.Prices
def keepCols (ids : Word) (T : Table) (s : Word) : Word :=
  (List.range 3).filter fun j =>
    let xs := Cells.activeInputs Guarded.localQuery T ids (List.range 3) j
    s.all (fun x => xs.contains x)
#eval do
  for b in [false,true] do
    let t := tight b
    for s in [[3],[4],[3,4],[4,3,4]] do
      IO.println ((keepCols [3,4] t s).flatMap fun j =>
        [j,(t 3 j).getD 99,(t 4 j).getD 99])
#eval do
  for b in [false,true] do
    IO.println (keepCols [3] (Capping.lone 0 b) [3])
""" + excerpt[excerpt.index("def native"):excerpt.index("def compareNative")]+ f"""
def noBase : Table := fun x i => if i={root} then none else native 1 x i
#eval do
  for t in [native 1,noBase] do
    IO.println (keepCols [{a},{c}] t [{a},{c}])
    IO.println ((List.range 3).filter fun j => (t {a} j).isSome && (t {c} j).isSome)
"""
    lines=iter(execute(src,where,build))
    def profile():
        flat=json.loads(next(lines))
        return {j:(u,v) for j,u,v in zip(flat[::3],flat[1::3],flat[2::3])}
    def face(t,x,y):
        costs={j:x*u+y*v for j,(u,v) in t.items()}
        val=min(costs.values())
        return val,[j for j,z in costs.items() if val==z]
    pairs=[[profile() for _ in range(4)] for _ in range(2)]
    tests=ties=0
    for s in range(4):
        t,u=pairs[0][s],pairs[1][s]
        assert t=={0:(2,3),1:(1,4),2:(4,1)}
        assert u=={0:(3,2),1:(1,4),2:(4,1)}
        for x in ([0] if s==1 else range(-5,6)):
            for y in ([0] if s==0 else range(-5,6)):
                h=face(t,x,y)
                assert h==face(u,x,y)
                tests+=1
                ties+=len(h[1])>1
    assert [json.loads(next(lines)) for _ in range(2)]==[[1],[1]]
    native=[json.loads(l) for l in lines]
    assert native==[[a],sorted([a,root]),[a],[a]]
    hist_cost={root:(1,2),a:(0,1)}
    assert [face({j:hist_cost[j] for j in ys},-1,-1)[0] for ys in native]==[-1,-3,-1,-1]
    print("signed directions by support",tests,"including ties",ties)
    print("native retained and eligible, then hidden base omitted",native)


if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="signed-check-") as folder:
        run(Path(folder))
