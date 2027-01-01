"""Test clipping against every certificate and leaf optimization."""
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
        compile_unit("LeafOrder")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()





from itertools import combinations
from functools import lru_cache



from leaf_route_control import PRE,shared,again,chain,sparse,term,path,leaves,depth,joint,restrictions,optima,least,ready


from reward_pin_control import branches


def run(where,build=True):
    src="import LeafOrder"+PRE+"""
def chain := CHAIN
def again := AGAIN
#eval do
  IO.println [leaves again,leaves (prune again [] (fun _ => false))]
  for m in [3,4,5] do
    let c := clip (m-2) chain
    IO.println [depth c,leaves c,visits c]
    IO.println ((List.range (2^m)).map (fun x => card (route (input x) c)))
""".replace("CHAIN",term(chain)).replace("AGAIN",term(again))
    got=iter(execute(src,where,build))
    assert json.loads(next(got))==[3,2]
    checked=0
    for m in (3,4,5):
        vals=joint(chain,m)
        checked+=restrictions(chain,m,vals)
        a,b=optima(vals)
        c=least(tuple(vals))
        assert json.loads(next(got))==[a,c,c]==[m-2,m-1,m-1] and b==m-2
        ok=[(mask,v) for mask,v,t in branches(vals) if ready(t)]
        shortest=[min(mask.bit_count() for mask,v in ok if x&mask==v) for x in range(1<<m)]
        assert shortest==json.loads(next(got))
    assert next(got,None) is None
    print(checked,"restrictions, clipping gives 2, 3, 4 leaves, repeated query pruned")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="leaf-clip-") as folder:
        run(Path(folder))
