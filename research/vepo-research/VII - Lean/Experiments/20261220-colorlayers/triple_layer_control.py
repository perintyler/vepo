"""Test shared deletions with separate flips in each layer."""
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
        compile_unit("TripleLayers")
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
    src="import TripleLayers"+OPEN+"""
#eval do
  for (t,ss) in casesList do
    for d in front (edges t ss) [0,1,2,3] 2 [] do
      let ls := layers t ss d
      IO.println d
      IO.println ls.length
      for x in [[],[0],[1],[2],[0,1,2,3]] do
        IO.println (passes ls (x++d))
    IO.println "end"
  IO.println (passes (layers [Alternating.a,Alternating.b] switchSites [2]) [2])
  let edge := fun (i j : Nat) => (⟨i,j,fun x y => if x && y then 1 else 0⟩ : CutModel.File)
  let ls := [[edge 0 1,edge 1 2,edge 2 0],[edge 2 3,edge 3 4,edge 4 2]]
  for d in [[],[0],[4],[2],[0,4]] do IO.println (passes ls d)
"""
    got=iter(execute(src,where,build))
    n=ok=0
    for t,ss in examples():
        c=costs(t,ss)
        while (line:=next(got))!="end":
            d=json.loads(line)
            assert int(next(got))==2**len(d)
            for e in [[],[0],[1],[2],list(range(4))]:
                p=compare(c,d+e)[1]!=99
                assert next(got)==str(p).lower()
                n+=1
                ok+=p
    assert list(got)==["true","false","false","false","true","true"] and 0<ok<=n
    print(n,"layer tests,",ok,"successes, separate flips accepted, two triangles checked")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="triple-layer-") as folder:
        run(Path(folder))
