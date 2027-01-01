"""Check all feasible triples with at most six physical labels on independent tables."""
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
        compile_unit("LeafSpectrum")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()





from itertools import combinations
from functools import lru_cache



from leaf_route_control import PRE,shared,again,chain,sparse,term,path,leaves,depth,joint,restrictions,optima,least,ready


from leaf_paint_control import paint,shapes


def run(where,build=True):
    shape={(depth(p),leaves(p)):p for p in shapes(4)}
    tests=[(d,n,k) for n in range(5) for d in range(n+1) for k in range(n+1,(1<<d)+1)]
    cases=[(paint(shape[d,k],0,n),n+2 if n else 0) for d,n,k in tests]
    src="import LeafSpectrum"+PRE+"""
def casesList : List (Plan × Nat) := INPUT
#eval do
  for (p,m) in casesList do
    IO.println [depth p,card (queries p),visits p]
    for x in List.range (2^m) do IO.println (route (input x) p)
""".replace("INPUT","["+",".join(f"({term(p)},{m})" for p,m in cases)+"]")
    got=iter(execute(src,where,build))
    checked=0
    for (p,m),abc in zip(cases,tests,strict=True):
        assert tuple(json.loads(next(got)))==abc
        for x in range(1<<m):
            assert json.loads(next(got))==list(path(p,x))
        vals=joint(p,m)
        checked+=restrictions(p,m,vals)
        assert (*optima(vals),least(tuple(vals)))==abc
    assert next(got,None) is None
    assert (0,0,1) in tests and (4,4,16) in tests and (1,2,3) not in tests
    print(len(tests),"triples up to six labels,",checked,"restrictions and independent minima")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="leaf-spectrum-") as folder:
        run(Path(folder))
