"""Exercise sharp unit offsets and distinguish one versus two record types."""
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
        compile_unit("UnaryGap")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()





def run(where,build=True):
    src="""import UnaryGap
open CutModel CutModel.Alignment.Residual CutModel.Alignment.Residual.Unary
#eval do
  for m in List.range 9 do
    IO.println (solve [0,1] (spike m) m)
    IO.println (solve [0,1] (missing m) m)
  for n in List.range 4 do
    IO.println (energy [Alternating.a,Alternating.b] exampleFile (fun i => Nat.testBit n i))
  IO.println (decideOne [0,1,2] triple)
"""
    expected=[]
    for m in range(9):
        expected.extend([str([2*m]),"[]" if m else "[0]"])
    assert execute(src,where,build)==expected+["2","2","2","0","false"]
    print("nine offset and separation pairs, two-letter costs [2,2,2,0], triple rejected")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="gap-tests-") as folder:
        run(Path(folder))
