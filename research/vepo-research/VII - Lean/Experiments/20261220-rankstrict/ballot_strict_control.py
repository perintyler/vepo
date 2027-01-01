"""Cross-check Lean strict cutoffs and graph scores including multiple lengths."""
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
        compile_unit("BallotProbe")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()





from relay_price_control import cloned, examples, routes, best


def scores(p,h,w):
    r=routes(p,h)
    candidates=set.intersection(*({c for c,_ in r[x]} for x in w))
    return {c:sum(min(n for j,n in r[x] if j==c) for x in w) for c in candidates}


def run(where,build=True):
    src="""import BallotProbe
open Envelope.Ballot
#eval do
  for l in List.range 5 do
    IO.println ((List.range 5).map fun m => cutoff m (List.replicate l 0))
"""
    cuts=[json.loads(s) for s in execute(src,where,build)]
    assert cuts==[[2*m+1+2*n for m in range(5)] for n in range(1,6)]
    total=absent=0
    for h,n,m in product(examples(),range(1,6),range(5)):
        for w in product((0,1),repeat=n):
            s=cuts[n-1][m]
            p,v=cloned(3,s,w+w)
            profile=scores(p,h,v)
            old=best(h,w)
            target=old[1] if old and old[0]<=m else 3+s
            assert profile[3+s]==6*n+2*m+1
            if old:
                assert profile[old[1]]==6*n+2*old[0]
            for direction in (-1,1):
                winner=min(profile,key=lambda i:(profile[i],direction*(i>=3),i))
                assert target==winner
            total+=1
            absent+=int(not old)
    print(total,"doubled thresholds,",absent,"absent, no winner changes at opposite fresh priorities")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="relay-2-") as folder:
        run(Path(folder))
