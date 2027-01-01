"""Compare exact pairwise recognition to independent finite truth tables."""
from itertools import product
from pathlib import Path
import os
import re
import subprocess
import tempfile

import json
from suffix_row_control import word, row, score

from suffix_site_control import examples, source, masks, render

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
        compile_unit("PairwiseTest")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()





def costs(t,ss):
    src={x:render(ss,x) for x in masks(ss)}
    return {x:len(t)+len(w)-2*score(w,t) for x,w in src.items()}


def range_of(c,i,j):
    def v(x,a,b):
        return c[tuple(a if k==i else b if k==j else y for k,y in enumerate(x))]
    return {v(x,0,0)+v(x,1,1)-v(x,0,1)-v(x,1,0) for x in c}

def pairwise(c):
    n=len(next(iter(c)))
    return all(len(range_of(c,i,j))==1 for i in range(n) for j in range(n))


START="""
open CutModel CutModel.Records CutModel.Alignment.Residual CutModel.Alignment.Residual.PairwiseCost
def casesList : List (Word × List Site) := SAMPLES
def inputBits (n : Nat) : Bits := fun i => n.testBit i
def valueOf (x : Bits) := (List.range 4).foldl (fun a i => a+(if x i then 2^i else 0)) 0
""".replace('SAMPLES',source())


def run(where,build=True):
    src="import PairwiseTest"+START+"""
#eval do
  for (t,ss) in casesList do
    let h := exactTest t ss
    IO.println h
    if h then
      let fs := tables (ss.map Site.i) (energy t ss)
      IO.println ((List.range 16).map fun n => price fs (inputBits n))
"""
    got=iter(execute(src,where,build))
    n=0
    for t,ss in examples():
        c=costs(t,ss)
        h=pairwise(c)
        assert next(got)==str(h).lower()
        if h:
            n+=1
            r=len(next(iter(c)))
            assert json.loads(next(got))==[c[tuple(x>>j&1 for j in range(r))] for x in range(16)]
    assert next(got,None) is None and 0<n<len(examples())
    print(len(examples()),"files",n,"pairwise",n*16,"exact table comparisons")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="pairtests-") as folder:
        run(Path(folder))
