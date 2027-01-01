"""Check the entire family of valid switches against lattice inequalities."""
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
        compile_unit("PairwiseSystem")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()






def run(where,build=True):
    src="import PairwiseSystem"+START+"""
#eval do
  for (t,ss) in casesList do
    IO.println (((findFlip t ss).map valueOf).getD 99)
    for n in List.range 16 do
      let s := inputBits n
      IO.println ((system t ss).all fun e => (s e.i ^^ s e.j)==e.b)
"""
    got=iter(execute(src,where,build))
    ok=0
    for t,ss in examples():
        c=costs(t,ss)
        q=int(next(got))
        allowed=[valid(c,assignment(n,c)) for n in range(16)]
        assert all(next(got)==str(p).lower() for p in allowed)
        assert (q!=99)==any(allowed)
        if q!=99:
            ok+=1
            assert allowed[q]
    assert next(got,None) is None
    print(16*len(examples()),"sign checks,",ok,"switchable to submodularity")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="flip-tests-") as folder:
        run(Path(folder))
