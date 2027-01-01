"""Cross-check uniform weights by explicit path enumeration."""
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
        compile_unit("LeafMass")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()





from itertools import combinations
from functools import lru_cache



from leaf_route_control import PRE,shared,again,chain,sparse,term,path,leaves,depth,joint,restrictions,optima,least,ready


def trees(d):
    if d==0:
        return [None]
    smaller=trees(d-1)
    return [None]+[(i,l,r) for i in (0,1,2) for l in smaller for r in smaller]


def follow(p,v):
    return tuple((j,v>>j&1) for j in path(p,v))


def run(where,build=True):
    ps=trees(2)+[chain,sparse]
    src="import LeafMass"+PRE+"""
def ps : List Plan := INPUT
#eval do
  for p in ps do
    IO.println [leaves p,visits p,((List.range 32).map (fun x => 2^card (route (input x) p))).sum]
""".replace("INPUT","["+",".join(map(term,ps))+"]")
    got=iter(execute(src,where,build))
    bad=0
    for p in ps:
        answers={follow(p,x) for x in range(32)}
        total=sum(2**len(set(path(p,x))) for x in range(32))
        assert total==32*len(answers)
        assert json.loads(next(got))==[leaves(p),len(answers),total]
        bad+=total!=sum(2**len(path(p,x)) for x in range(32))
    assert next(got,None) is None and bad
    print(len(ps),"trees with irrelevant and repeated bits,",bad,"fail with raw length")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="leaf-mass-") as folder:
        run(Path(folder))
