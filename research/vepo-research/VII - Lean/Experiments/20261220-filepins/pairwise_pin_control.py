"""Distinguish common switches after pinning and switches per branch."""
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
        compile_unit("PairwiseConflict")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()






def run(where,build=True):
    src="import PairwiseConflict"+START+"""
#eval do
  for (t,ss) in casesList do
    let es := system t ss
    for n in List.range 16 do
      let s := inputBits n
      IO.println (es.all fun e => e.i==0 || e.j==0 || (s e.i ^^ s e.j)==e.b)
  for n in List.range 8 do
    IO.println (crossing (inputBits n))
  for n in List.range 2 do
    IO.println (valueOf (byBranch (fun _ => n==1)))
"""
    got=iter(execute(src,where,build))
    for t,ss in examples():
        c=costs(t,ss)
        branches=[residual(c,[0],assignment(n,c)) for n in range(2)]
        for n in range(16):
            assert next(got)==str(all(valid(z,assignment(n,c)) for z in branches)).lower()
    c={}
    for n in range(8):
        x,y,z=(n>>i&1 for i in range(3))
        w=[y,x,z,x,1-y]
        c[x,y,z]=7-2*score(''.join(map(str,w)),'01')
        assert int(next(got))==c[x,y,z]
    branches=[residual(c,[2],(0,0,z)) for z in range(2)]
    assert all(valid(b,assignment(int(next(got)),c)) for b in branches)
    assert not any(all(valid(b,s) for b in branches) for s in c)
    assert next(got,None) is None
    print("672 common switch checks, both five-site branches pass separately, no common flip")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="pins-tests-") as folder:
        run(Path(folder))
