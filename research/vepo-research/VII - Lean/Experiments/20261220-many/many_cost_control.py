"""Check finite family bounds by enumerating all report words."""
from collections import Counter
from itertools import product
from pathlib import Path
import os
import re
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
        compile_unit("ManyExact")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def run(where,build=True):
    events=exact=0
    for k in range(1,6):
        for t in range(1,6):
            for s in range(t+1):
                # One shared symbol, then one private symbol per population.
                for n in range(4):
                    rows=[Counter(product([0]*s+[i+1]*(t-s),repeat=n)) for i in range(k)]
                    keys=set().union(*rows)
                    for c in range(1,k+1):
                        best=sum(sum(sorted((r[x] for r in rows),reverse=True)[:c]) for x in keys)
                        assert best==k*t**n-(k-c)*s**n
                        # On common words guess a cyclic interval of size c uniformly.
                        for i,row in enumerate(rows):
                            loss=sum(m for x,m in row.items() if not any(x)
                                     for j in range(k) if (i-j)%k>=c)
                            assert loss==(k-c)*s**n
                            events+=len(row)*k
                        exact+=1
    src="""import ManyExact
open Occupancy.Marginal.Stop.Sharp
def decode (x : Nat) := if x=0 then none else some x
#eval do
  for j in [1,2,3,4] do
    for i in List.range 5 do
      IO.println (fallback decode [0,i,0] j)
"""
    assert list(map(int,execute(src,where,build)))==[i or j for j in range(1,5) for i in range(5)]
    print("family and list bounds",exact,"weighted checks",events)

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="many-") as folder:
        run(Path(folder))
