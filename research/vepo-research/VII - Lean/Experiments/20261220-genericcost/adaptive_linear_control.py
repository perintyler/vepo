"""Stress integer linear test combination with cancellation and zero cases."""
from itertools import product
from pathlib import Path
import os
import re
import json
import subprocess
import tempfile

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
        compile_unit("AdaptiveFamily")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()





from itertools import combinations
from functools import lru_cache



def run(where,build=True):
    src="""import AdaptiveFamily
open CutModel CutModel.Alignment.Residual.PairwiseCost.Adaptive.SupportGap
def sample : Test := ⟨fun f => f (fun _ => false),fun _ _ => rfl⟩
#eval do
  for a in List.range 11 do
    for b in List.range 11 do
      let f : Energy := fun _ => Int.ofNat a-5
      let g : Energy := fun _ => Int.ofNat b-5
      let k := totalSize [sample] g + 1
      IO.println (sample.eval (fun x => mult k f x+g x))
"""
    got=iter(execute(src,where,build))
    for a,b in product(range(-5,6),repeat=2):
        c=int(next(got))
        assert c==(abs(b)+1)*a+b
        assert (c==0)==(a==b==0)
    assert next(got,None) is None
    print("121 integer combinations, 10 nontrivial cancellations prevented, zero retained")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="linear-tests-") as folder:
        run(Path(folder))
