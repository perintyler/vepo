"""Check oriented Bonferroni on repeated sets."""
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
        compile_unit("LayerShift")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()





from itertools import combinations
from functools import lru_cache



OPEN="""
open EndTrim.Layers
"""

def run(where,build=True):
    src="import LayerShift"+OPEN+"""
def band (xs : List Nat) (j : Nat) : Int :=
  ↑(((picks j xs).map fun s => ((List.range 3).filter fun x =>
    s.all fun m => Nat.testBit m x).length).sum : Nat)
#eval do
  for t in List.range 512 do
    let xs := [t%8,t/8%8,t/64]
    IO.println ((List.range 5).map fun k => alternating (band xs) k)
"""
    got=iter(execute(src,where,build))
    tight=gap=cases=0
    for t in range(512):
        row=[t%8,t//8%8,t//64]
        value=3-(row[0]|row[1]|row[2]).bit_count()
        bands=[sum(sum(all(x>>i&1 for x in group) for i in range(3))
                   for group in combinations(row,j)) for j in range(6)]
        for n,s in enumerate(json.loads(next(got))):
            diff=s-(-1)**n*value
            assert 0<=diff<=bands[n+1]
            assert s==sum((-1)**(n-j)*bands[j] for j in range(n+1))
            tight+=diff==bands[n+1]>0
            gap+=diff>0
            cases+=1
    assert next(got,None) is None and tight and gap
    print(cases,"truncations,",gap,"nonzero,",tight,"positive tight")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="layer-bounds-") as folder:
        run(Path(folder))
