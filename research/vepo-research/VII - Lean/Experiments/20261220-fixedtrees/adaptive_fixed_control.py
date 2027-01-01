"""Check fixed feasibility on duplicate allowed lists, and the quadratic equality."""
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
        compile_unit("AdaptiveFixed")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()





from adaptive_plan_control import compare


def run(where,build=True):
    src="import AdaptiveFixed"+START+"""
open CutModel.Alignment.Residual.PairwiseCost.Adaptive
#eval do
  for (t,ss) in casesList do
    for us in [[],[0],[1,1],[0,1,2,3]] do
      IO.println (enabled t ss us)
      match leastPlan t ss us with
      | none => IO.println "99"
      | some p =>
        IO.println (depth p)
        if exactTest t ss then IO.println (enabled t ss (route (fun _ => false) p).eraseDups)
"""
    got=iter(execute(src,where,build))
    n=eq=0
    for t,ss in examples():
        c=costs(t,ss)
        for us in [[],[0],[1,1],[0,1,2,3]]:
            d,k=compare(c,us)
            assert next(got)==str(k<99).lower()
            assert int(next(got))==d and (d<99)==(k<99)
            n+=k<99
            if pairwise(c):
                eq+=1
                assert d==k
                if d<99:
                    assert next(got)=="true"
    assert next(got,None) is None and 0<n<168
    print("168 equivalences,",n,"feasible,",eq,"pairwise equalities")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="fixed-tree-") as folder:
        run(Path(folder))
