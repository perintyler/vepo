"""Check bounded three-way branching against every small cover."""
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
        compile_unit("TripleBreadth")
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

from triple_edge_control import sets


def run(where,build=True):
    src="import TripleBreadth"+OPEN+"""
#eval do
  for (t,ss) in casesList do
    let es := edges t ss
    for us in [[],[1,1],[0,1,2,3]] do
      for n in List.range 4 do IO.println (front es us n [])
  IO.println (front [[0,1,2],[3,4,5]] (List.range 6) 2 []).length
"""
    got=iter(execute(src,where,build))
    cnt=0
    for t,ss in examples():
        es=expected(costs(t,ss))
        def covers(d):
            return all(d.intersection(e) for e in es)
        for us in [[],[1,1],list(range(4))]:
            for n in range(4):
                front=json.loads(next(got))
                assert len(front)<=3**n
                for d in front:
                    assert len(set(d))==len(d)<=n and set(d)<=set(us) and covers(set(d))
                for a in sets(sorted(set(us))):
                    if len(a)<=n and covers(a):
                        assert any(set(d)<=a for d in front)
                        cnt+=1
    assert list(got)==["9"]
    print("504 frontiers,",cnt,"dominated covers, two disjoint triples attain nine")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="triple-front-") as folder:
        run(Path(folder))
