"""Check triple spans and boundary failures of shorter end pads."""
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
        compile_unit("MarkerDemand")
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
    src="""import MarkerDemand
open EndTrim EndTrim.Layers EndTrim.Layers.Graph EndTrim.Layers.Blocks
def test (q g : Nat) (xs : List Nat) : IO Unit :=
  IO.println ((make q g xs).map Bool.toNat)
#eval do
"""+''.join(("#eval do\n" if i and i%160==0 else "")+f"  test {q} {g} {xs}\n" for i,(q,g,xs) in enumerate(inputs()))+"""
"""
    got=iter(execute(src,where,build))
    cases=off=right=0
    for q,g,xs in inputs():
        word=json.loads(next(got))
        marks=[i for i,x in enumerate(word) if not x]
        assert all(c-a>q for a,b,c in combinations(marks,3))
        assert all(q<=x<len(word)-q for x in marks)
        if marks:
            off+=marks[-1]>=len(word)-1-q
            right+=marks[-1]+q+g>len(word)-1
        cases+=1
    assert off and right
    assert any(c-a<=3 for a,b,c in combinations([3,4,6],3))
    print(cases,"triple tests,",off,"clipped and",right,"guard violations after dropping a tail B")
    assert next(got,None) is None

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="marker-2-") as folder:
        run(Path(folder))
