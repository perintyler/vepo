"""Check adaptive depths and returned minima against independent truth tables."""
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
        compile_unit("AdaptiveLeast")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()






from itertools import combinations
from functools import lru_cache


def compare(c,us):
    space=list(c)
    avail=tuple(i for i in sorted(set(us)) if i<len(space[0]))

    @lru_cache(None)
    def ok(vals):
        table=dict(zip(space,vals,strict=True))
        return pairwise(table) and any(valid(table,s) for s in table)

    def restrict(d,v):
        return tuple(residual(c,d,v).values())

    @lru_cache(None)
    def walk(d,v):
        if ok(restrict(d,v)):
            return 0
        options=[]
        for i in avail:
            if i not in d:
                options.append(max(walk(d+(i,),v[:i]+(b,)+v[i+1:]) for b in (0,1)))
        return min([99]+[a+1 for a in options])

    depth=walk((),space[0])
    size=next((k for k in range(len(avail)+1) for d in combinations(avail,k)
               if all(ok(restrict(d,v)) for v in c)),99)
    return depth,size


def run(where,build=True):
    src="import AdaptiveLeast"+START+"""
open CutModel.Alignment.Residual.PairwiseCost.Adaptive
#eval do
  for (t,ss) in casesList do
    for us in [[],[0],[1,1],[0,1,2,3]] do
      match leastPlan t ss us with
      | none => IO.println "99"
      | some p =>
        IO.println (depth p)
        IO.println (evaluate t ss p)
        IO.println (valueOf (play t ss p))
"""
    got=iter(execute(src,where,build))
    n=0
    depths=set()
    for t,ss in examples():
        c=costs(t,ss)
        for us in [[],[0],[1,1],[0,1,2,3]]:
            d,k=compare(c,us)
            assert int(next(got))==d
            if d<99:
                assert next(got)=="true"
                assert c[assignment(int(next(got)),c)]==min(c.values())
                n+=1
                depths.add(d)
    assert next(got,None) is None and 0<n<168
    print("168 adaptive searches,",n,"minima, depths",sorted(depths))

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="adaptive-tests-") as folder:
        run(Path(folder))
