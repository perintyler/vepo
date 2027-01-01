"""Compare state counts including repeated live indices with direct image sizes."""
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
        compile_unit("SuffixStates")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()






def run(where,build=True):
    src="""import SuffixStates
open CutModel.Records CutModel.Alignment CutModel.Alignment.Residual
def casesList : List (Word × List Site) := SAMPLES
#eval do
  for (t,ss) in casesList do
    for us in [[],[0],[1,1,2],[0,1,2,3,4]] do
      IO.println [(live us ss).length,(run (single t) (table t []) us ss).length,
        (run (sync t 0 1) (init t) us ss).length]
""".replace('SAMPLES',source())
    want=[]
    for t,ss in examples():
        for us in [[],[0],[1,1,2],[0,1,2,3,4]]:
            live=sorted(set(i for i,_,_ in ss)&set(us))
            a,b=set(),set()
            for x in masks(ss):
                trace=tuple(x[i] for i in live)
                a.add((trace,tuple(row(render(ss,x),t))))
                b.add((trace,tuple(tuple(row(render(ss,(i,j)+x[2:]),t))
                                   for i,j in product(range(2),repeat=2))))
            assert len(a)<=2**(len(t)+len(live))
            assert len(b)<=2**(4*len(t)+len(live))
            want.append([len(live),len(a),len(b)])
    assert list(map(json.loads,execute(src,where,build)))==want
    print(len(want),"bound checks with exact trace, row and quadruple counts")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="state-tests-") as folder:
        run(Path(folder))
