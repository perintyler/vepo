"""Compare active triples and all quadratic restrictions."""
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
        compile_unit("TripleEdges")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()






from itertools import combinations
from pairwise_table_control import range_of
from adaptive_plan_control import compare

OPEN=START+"""
open CutModel.Alignment.Residual.PairwiseCost.Triples
"""

from triple_row_control import expected

def sets(us):
    return [set(p) for n in range(len(us)+1) for p in combinations(us,n)]


def run(where,build=True):
    src="import TripleEdges"+OPEN+"""
#eval do
  for (t,ss) in casesList do IO.println (edges t ss)
"""
    got=iter(execute(src,where,build))
    yes=no=0
    for t,ss in examples():
        c=costs(t,ss)
        edges=json.loads(next(got))
        assert {tuple(e) for e in edges}==expected(c)
        for d in sets(range(len(next(iter(c))))):
            ok=all(d.intersection(e) for e in edges)
            assert ok==all(pairwise(residual(c,d,v)) for v in c)
            yes+=ok
            no+=not ok
    assert next(got,None) is None and 0<no<yes
    print("42 graphs,",yes,"quadratic sets,",no,"failed covers")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="triple-edges-") as folder:
        run(Path(folder))
