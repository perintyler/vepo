"""Check the whole autocorrelation by enumeration of marker pairs."""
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
        compile_unit("MarkerLinks")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()





from itertools import combinations
from functools import lru_cache




def inputs():
    for q in range(1,6):
        for g in range(q+1):
            for r in range(4):
                for xs in product(range(g+1,q+2),repeat=r):
                    yield q,g,list(xs)

def run(where,build=True):
    src="""import MarkerLinks
open EndTrim EndTrim.Layers EndTrim.Layers.Graph EndTrim.Layers.Blocks
def test (q g : Nat) (xs : List Nat) : IO Unit :=
  IO.println (slots ((make q g xs).map Bool.not))
#eval do
"""+''.join(("#eval do\n" if i and i%160==0 else "")+f"  test {q} {g} {xs}\n" for i,(q,g,xs) in enumerate(inputs()))+"""
"""
    got=iter(execute(src,where,build))
    cases=wrong=0
    for q,g,xs in inputs():
        marks=json.loads(next(got))
        wanted=sorted(x for x in xs if x<=q)
        observed=sorted(j-i for i,j in combinations(marks,2) if j-i<=q)
        assert observed==wanted
        if len(xs)>1:
            compressed=[x-(i//2) for i,x in enumerate(marks)]
            wrong+=sorted(j-i for i,j in combinations(compressed,2) if j-i<=q)!=wanted
        cases+=1
    assert wrong
    print(cases,"distance lists,",wrong,"failures with one fewer B per separator")
    assert next(got,None) is None

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="marker-1-") as folder:
        run(Path(folder))
