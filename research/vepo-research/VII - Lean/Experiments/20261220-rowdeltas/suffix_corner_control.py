"""Compare mixed differences to direct enumeration of consistent assignments."""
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
        compile_unit("SuffixInteractions")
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


def run(where,build=True):
    src="""import SuffixInteractions
open CutModel.Records CutModel.Alignment.Residual
def casesList : List (Word × List Site) := SAMPLES
#eval do
  for (t,ss) in casesList do
    for i in [0,1,2,3] do
      for j in [0,1,2,3] do
        IO.println (interactions t ss i j)
""".replace('SAMPLES',source())
    expected=[]
    for t,ss in examples():
        c=costs(t,ss)
        for i,j in product(range(4),repeat=2):
            expected.append(sorted(range_of(c,i,j)))
    got=[sorted(json.loads(z)) for z in execute(src,where,build)]
    assert got==expected
    assert any(min(q)<0 for q in got) and any(max(q)>0 for q in got)
    print(len(got),"ranges",sum(len(q)>1 for q in got),"nonconstant",sorted({i for q in got for i in q}))

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="corner-tests-") as folder:
        run(Path(folder))
