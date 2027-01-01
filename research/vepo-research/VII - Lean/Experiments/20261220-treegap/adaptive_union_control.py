"""Count fixed pins, leaves and repeated queries."""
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
        compile_unit("AdaptiveUnion")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()





from adaptive_plan_control import compare


def run(where,build=True):
    src="import AdaptiveUnion"+START+"""
open CutModel.Alignment.Residual.PairwiseCost.Adaptive
#eval do
  for (t,ss) in casesList do
    let some p := leastPlan t ss [0,1,2,3] | throw (IO.userError "no plan")
    let d := (queries p).eraseDups
    IO.println [depth p,leaves p,d.length]
    IO.println (enabled t ss d)
  let p : Plan := .ask 1 .leaf (.ask 1 .leaf .leaf)
  IO.println [depth p,leaves p,(queries p).length,(queries p).eraseDups.length]
  IO.println (evaluate goal cubic p)
  IO.println (evaluate goal cubic .leaf)
"""
    got=iter(execute(src,where,build))
    n=0
    for t,ss in examples():
        c=costs(t,ss)
        d,k=compare(c,range(4))
        depth,leaves,distinct=json.loads(next(got))
        assert d==depth and d<=k<=distinct<leaves<=2**depth
        assert next(got)=="true"
        n+=distinct<leaves-1
    assert json.loads(next(got))==[2,3,2,1]
    assert list(got)==["true","false"]
    print("42 tree bounds,",n,"with repeated nodes, duplicate unbalanced plan passes, leaf fails")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="tree-union-") as folder:
        run(Path(folder))
