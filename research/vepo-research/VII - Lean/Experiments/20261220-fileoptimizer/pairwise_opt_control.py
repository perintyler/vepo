"""Verify switched cuts and minimizers against the full finite lattice."""
from itertools import product
from pathlib import Path
import os
import re
import subprocess
import tempfile

import json
from suffix_row_control import word, row, score

from suffix_site_control import examples, source, masks, render

from pairwise_table_control import START, costs, pairwise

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
        compile_unit("PairwiseBeyond")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()





def residual(c,k,v):
    return {x:c[tuple(b if i in k else a for i,(a,b) in enumerate(zip(x,v)))] for x in c}


def valid(c,s):
    def flip(x):
        return tuple(a^b for a,b in zip(x,s))
    r={x:c[flip(x)] for x in c}
    return all(r[tuple(map(min,x,y))]+r[tuple(map(max,x,y))]<=r[x]+r[y]
               for x in r for y in r)


def assignment(n,c):
    return tuple(n>>i&1 for i in range(len(next(iter(c)))))


def run(where,build=True):
    src="import PairwiseBeyond"+START+"""
#eval do
  for (t,ss) in casesList do
    IO.println (network t ss).isSome
    for d in [[],[0],[0,1,2,3]] do
      IO.println (((search t ss d).map valueOf).getD 99)
  IO.println (network goal cubic).isSome
  for n in List.range 8 do
    let x := inputBits n
    IO.println (min (CutModel.value gateNet x (inputBits 0)) (CutModel.value gateNet x (inputBits 1)))
"""
    got=iter(execute(src,where,build))
    n=0
    for t,ss in examples():
        c=costs(t,ss)
        h=pairwise(c)
        ok=h and any(valid(c,s) for s in c)
        assert next(got)==str(ok).lower()
        for k in [[],[0],[0,1,2,3]]:
            r=int(next(got))
            solvable=h and all(any(valid(residual(c,k,v),s) for s in c) for v in c)
            assert (r!=99)==solvable
            if solvable:
                assert c[assignment(r,c)]==min(c.values())
                n+=1
    assert list(got)==["false"]+["4"]*7+["2"]
    print("42 network tests, 126 pin results,",n,"minimizers, exact auxiliary cubic")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="optimize-tests-") as folder:
        run(Path(folder))
