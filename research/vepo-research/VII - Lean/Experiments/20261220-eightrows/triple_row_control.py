"""Check synchronized third differences directly against truth tables."""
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
        compile_unit("TripleRows")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()






from itertools import combinations
from pairwise_table_control import range_of
from adaptive_plan_control import compare

OPEN=START+"""
open CutModel.Alignment.Residual.PairwiseCost.Triples
"""

def differences(c,i,j,k):
    def value(x,b):
        y=list(x)
        y[k]=b
        def at(a,b):
            z=y.copy()
            z[i],z[j]=a,b
            return c[tuple(z)]
        return at(0,0)+at(1,1)-at(0,1)-at(1,0)
    return {value(x,1)-value(x,0) for x in c}


def expected(c):
    return {p for p in combinations(range(len(next(iter(c)))),3)
            if differences(c,*p)!={0}}


def run(where,build=True):
    src="import TripleRows"+OPEN+"""
#eval do
  for (t,ss) in casesList do
    let ls := ((ss : List Site).map Site.i).eraseDups
    for i in ls do
      for j in ls do
        for k in ls do
          if i < j && j < k then
            IO.println [i,j,k]
            IO.println (values t ss i j k)
    IO.println (values t ss 0 0 0)
  IO.println (values goal (cubic ++ [(⟨3,[],[]⟩ : Site)]) 0 1 3)
"""
    got=iter(execute(src,where,build))
    varied=spurious=total=0
    for t,ss in examples():
        c=costs(t,ss)
        for _ in combinations(range(len(next(iter(c)))),3):
            p=json.loads(next(got))
            diff=differences(c,*p)
            assert set(json.loads(next(got)))==diff
            i,j,k=p
            r=[range_of(residual(c,[k],v),i,j) for v in c]
            wrong={a-b for a in r[-1] for b in r[0]}
            spurious+=wrong!=diff
            varied+=len(diff)>1
            total+=1
        assert json.loads(next(got))==[0]
    extra={x:4-2*x[0]*x[1]*x[2] for x in product(range(2),repeat=4)}
    shifted=range_of(extra,0,1)
    assert {a-b for a in shifted for b in shifted}=={-2,0,2}
    assert set(json.loads(next(got)))==differences(extra,0,1,3)=={0}
    assert next(got,None) is None
    print("Ignored fourth bit rejects independent ±2, synchronized result zero")
    print(total,"triples,",varied,"varying,",spurious,"independent background mismatches, 42 diagonals")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="triple-row-") as folder:
        run(Path(folder))
