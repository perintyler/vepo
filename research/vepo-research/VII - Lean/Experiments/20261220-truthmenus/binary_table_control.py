"""Compare compiled signed truth tables with independent costs."""
from itertools import product
from pathlib import Path
import os
import re
import json
import subprocess
import tempfile

from alternating_control import lcs

from clause_layout_control import PRELUDE,dist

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
        compile_unit("BinaryUniversal")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




READ="""
def tab (v : List Int) (x : Bits) := v[(if x 0 then 1 else 0)+(if x 1 then 2 else 0)]?.getD 0
"""

def verify(got,values,scale):
    m=int(next(got))
    k=int(next(got))
    length=0
    for v in values:
        w=json.loads(next(got))
        d=int(next(got))
        assert d==dist(w,m)==k+scale*v
        length+=len(w)*2*m
    return length


def run(where,build=True):
    data=[[-1],[0],[1],[0,1,1,0],[-2,1,0,-1],[0,0,0,1],[1,-1,1,-1]]
    src="import BinaryUniversal"+PRELUDE+READ+"""
#eval do
  for v in (VALUES : List (List Int)) do
    let f := tab v
    let vs := if v.length=1 then [] else [0,1]
    let cs := clauses vs f
    IO.println cs.length
    IO.println (costShift vs f)
    for n in List.range v.length do
      inspectFile cs [] (assignment n)
  let cs := clauses [0,0,1] (tab [0,0,0,1])
  IO.println cs.length
  IO.println (costShift [0,0,1] (tab [0,0,0,1]))
  for n in List.range 4 do
    inspectFile cs [] (assignment n)
""".replace("VALUES",str(data))
    got=iter(execute(src,where,build))
    count=sum(verify(got,v,2) for v in data+[[0,0,0,1]])
    assert next(got,None) is None and count<1000000
    print("eight signed tables including repeated support",count,"independent DP cells")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="signed-tests-") as folder:
        run(Path(folder))
