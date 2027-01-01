"""Audit minimum allowed fixed size and exact optimum with independent enumeration."""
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
        compile_unit("TripleRapid")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env,timeout=15)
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
    src="import TripleRapid"+OPEN+"""
open CutModel.Alignment.Residual.PairwiseCost.Adaptive.SupportGap.Five
#eval do
  for (t,ss) in casesList do
    for us in [[],[0],[1,1],[0,1,2,3]] do
      match CutModel.Alignment.Residual.PairwiseCost.Triples.rapid t ss us with
      | none => IO.println "fail"
      | some (d,x) =>
        IO.println d
        IO.println (valueOf x)
  let edge := fun (i j : Nat) => (⟨i,j,fun x y => if x && y then 1 else 0⟩ : CutModel.File)
  let ls := [[edge 0 1,edge 1 2,edge 2 0],[edge 2 3,edge 3 4,edge 4 2]]
  let us := [0,1,2,3,4,4]
  IO.println (Repair.core (passes ls) us [])
  IO.println (Repair.seek (passes ls) us 1 [])
  IO.println (Repair.seek (passes ls) [0,4] 1 [])
  IO.println (Repair.core (passes ls) [] [])
  let cycle := [(List.range 7).map fun i => edge i ((i+1)%7)]
  IO.println (Repair.core (passes cycle) (List.range 7) [])
  let some (d,x) := CutModel.Alignment.Residual.PairwiseCost.Triples.rapid (Alternating.target cs.length) (Alternating.file cs []) (List.range 5) | throw (IO.userError "no solution")
  IO.println [d.length,(12+amount x).toNat]
"""
    got=iter(execute(src,where,build))
    n=0
    for t,ss in examples():
        c=costs(t,ss)
        for us in [[],[0],[1,1],list(range(4))]:
            d=next(got)
            k=compare(c,us)[1]
            if d=="fail":
                assert k==99
                continue
            d=json.loads(d)
            assert len(set(d))==len(d)==k and set(d)<=set(us)
            assert compare(c,d)[1]==k
            assert c[assignment(int(next(got)),c)]==min(c.values())
            n+=1
    assert set(json.loads(next(got))) in [{0,1,2},{2,3,4}]
    outputs=[next(got) for _ in range(3)]
    assert outputs==["(some [2])","none","[]"],outputs
    assert json.loads(next(got))==list(range(7)) and json.loads(next(got))==[3,12] and next(got,None) is None
    assert 0<n<168
    print("168 fixed searches,",n,"optimal sets and minimizers, overlap, 7-cycle, five-bit optimum 12 with three pins")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="triple-solve-") as folder:
        run(Path(folder))
