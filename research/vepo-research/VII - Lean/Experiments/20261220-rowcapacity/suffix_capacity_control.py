"""Exercise the full binary row family, sharp targets and a repeated-letter obstruction."""
from itertools import product
from pathlib import Path
import os
import re
import subprocess
import tempfile

import json
from suffix_row_control import word, row, score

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
        compile_unit("SuffixSharp")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()






def run(where,build=True):
    src="""import SuffixSharp
open CutModel.Records CutModel.Alignment CutModel.Alignment.Residual
#eval do
  for n in List.range 8 do
    IO.println (profiles n)
  let t : Word := [none,none,some 0]
  let r := table t [some 0,none,none]
  IO.println r
  IO.println (table t (drops t r))
"""
    data=list(map(json.loads,execute(src,where,build)))
    for n,vs in enumerate(data[:-2]):
        t='0123456'[:n]
        wanted={tuple(row(''.join(c for c,b in zip(t,m) if b),t))
                for m in product(range(2), repeat=n)}
        assert len(vs)==len(wanted)==2**n and set(map(tuple,vs))==wanted
    assert len(data)==10 and data[-2:]==[row("100","001"),row("01","001")]
    assert data[-2]!=data[-1]
    print("profile families up to length seven",list(map(len,data[:-2])),"failed representative",data[-2:])

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="capacity-tests-") as folder:
        run(Path(folder))
