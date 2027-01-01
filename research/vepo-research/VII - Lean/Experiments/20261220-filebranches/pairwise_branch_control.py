"""Check branch feasibility and optimality after specializing each copy."""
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

from pairwise_opt_control import residual, valid, assignment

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
        compile_unit("PairwiseBranches")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()






def run(where,build=True):
    src="import PairwiseBranches"+START+"""
#eval do
  for (t,ss) in casesList do
    for d in [[],[0],[1,1],[0,1,2,3]] do
      IO.println (((solveFile t ss d).map valueOf).getD 99)
  let t := [Alternating.a,Alternating.b]
  IO.println (exactTest t switchSites)
  IO.println (((solveFile t switchSites [2]).map crossing).getD 99)
"""
    got=iter(execute(src,where,build))
    n,extra=0,0
    for t,ss in examples():
        c=costs(t,ss)
        for k in [[],[0],[1,1],[0,1,2,3]]:
            q=int(next(got))
            branches=[residual(c,k,v) for v in c]
            ok=all(pairwise(b) and any(valid(b,s) for s in c) for b in branches)
            assert (q!=99)==ok
            if ok:
                n+=1
                extra+=not pairwise(c)
                assert c[assignment(q,c)]==min(c.values())
    assert list(got)==["false","3"]
    print("168 branch sets,",n,"minima,",extra,"with nonpairwise input, conflict optimum 3")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="branch-tests-") as folder:
        run(Path(folder))
