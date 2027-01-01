"""Check exact lengths, end guards and adjacent markers."""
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
        compile_unit("MarkerSafe")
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
    src="""import MarkerSafe
open EndTrim EndTrim.Layers EndTrim.Layers.Graph EndTrim.Layers.Blocks
def test (q g : Nat) (xs : List Nat) : IO Unit :=
  IO.println ((make q g xs).map Bool.toNat)
#eval do
"""+''.join(("#eval do\n" if i and i%160==0 else "")+f"  test {q} {g} {xs}\n" for i,(q,g,xs) in enumerate(inputs()))+"""
  test 2 2 [2]
"""
    got=iter(execute(src,where,build))
    cases=0
    for q,g,xs in inputs():
        row=json.loads(next(got))
        marks=[i for i,x in enumerate(row) if not x]
        assert len(row)==g+q+max(0,g-1)+len(xs)*(q+1)+sum(xs)
        assert len(marks)==2*len(xs)
        assert all(q+g<=i<len(row)-q and i+q+g<=len(row) for i in marks)
        assert all(j-i>g for i,j in zip(marks,marks[1:]))
        cases+=1
    bad=json.loads(next(got))
    assert bad[4:7]==[0,1,0]
    print(cases,"block schedules, one failing minimum spacing")
    assert next(got,None) is None

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="marker-0-") as folder:
        run(Path(folder))
