"""Build a simultaneous five-bit example and test every partial assignment."""
from itertools import product
from pathlib import Path
import os
import re
import json
import subprocess
import tempfile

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
        compile_unit("AdaptiveCardinality")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()





from itertools import combinations
from functools import lru_cache



from itertools import permutations

PRE="""
open CutModel CutModel.Alignment.Residual.PairwiseCost.Adaptive
open CutModel.Alignment.Residual.PairwiseCost.Adaptive.SupportGap
def plan : Plan := .ask 0 (.ask 1 .leaf .leaf) (.ask 2 .leaf .leaf)
def input (n : Nat) : Bits := fun i => n.testBit i
"""

def path(v):
    return (0,2 if v&1 else 1)


from adaptive_spectrum_control import ready, optima


def joint():
    # Every nonzero earlier test stays nonzero after multiplication by 9.
    # A new term in [-1,1] changes any third difference by at most eight.
    vals=[0]*32
    for v in range(32):
        for i in path(v):
            for j,k in combinations([b for b in range(5) if b!=i],2):
                def mixed(u):
                    a,b=1<<j,1<<k
                    y=u&~(a|b)
                    return vals[y]+vals[y|a|b]-vals[y|a]-vals[y|b]
                if mixed(v)!=mixed(v^(1<<i)):
                    continue
                cond=sum(1<<b for b in set(path(v))|{j,k})
                sign=-1 if ((v>>j)^(v>>k))&1==0 else 1
                vals=[9*a+(sign if (x^v)&cond==0 else 0) for x,a in enumerate(vals)]
                assert mixed(v)-mixed(v^(1<<i))==-1
    return vals


def run(where,build=True):
    vals=joint()
    src="import AdaptiveCardinality"+PRE+"""
def costs : Array Int := #TABLE
def rank (v : Bits) := (List.range 5).foldl (fun n i => n+(if v i then 2^i else 0)) 0
def f : Energy := fun x => costs[rank x]!
#eval do
  let qs := demands (List.range 5) plan
  IO.println qs.length
  IO.println (qs.all fun t => decide (t.eval f != 0))
  for x in List.range 32 do
    IO.println (route (input x) plan)
""".replace("TABLE",str(vals))
    got=iter(execute(src,where,build))
    assert next(got)=="768" and next(got)=="true"
    for v in range(32):
        assert json.loads(next(got))==list(path(v))
    assert next(got,None) is None and optima(vals)==(2,3)
    count=ok=0
    for mask in range(32):
        for v in range(32):
            if v&mask!=v:
                continue
            table=[val for x,val in enumerate(vals) if x&mask==v]
            predicted=mask.bit_count()>=3 or all(mask>>i&1 for i in path(v))
            assert ready(table)==predicted
            ok+=predicted
            count+=1
    assert count==243 and 0<ok<count
    print("768 simultaneous changes, 243 partial assignments,",ok,"ready, optima 2 and 3")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="joint-gates-") as folder:
        run(Path(folder))
