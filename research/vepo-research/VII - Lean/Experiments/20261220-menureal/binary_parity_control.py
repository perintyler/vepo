"""Check all three-index parity decisions and explicit signed compilers."""
from itertools import product
from pathlib import Path
import os
import re
import json
import subprocess
import tempfile

from alternating_control import lcs

from clause_layout_control import PRELUDE,dist

from binary_table_control import READ,verify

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
        compile_unit("BinaryCompile")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()





def run(where,build=True):
    data=[[0,1,1,0],[0,0,0,2],[-1,0,0,1],[1,-1,1,-1],[0,1,-1,2]]
    src="import BinaryCompile"+PRELUDE+READ+"""
def cube (n : Nat) (x : Bits) : Int :=
  let k := (if x 0 then 1 else 0)+(if x 1 then 2 else 0)+(if x 2 then 4 else 0)
  if n.testBit k then 1 else 0
#eval do
  for n in List.range 256 do
    IO.println (check [0,1,2] (cube n))
  for v in (VALUES : List (List Int)) do
    let f := tab v
    let vs := [0,1]
    let ls := slopes f vs
    let cs := liftFile vs f (f base) ls
    IO.println (check vs f)
    IO.println cs.length
    IO.println (costShift (vs++ls.map Prod.fst) (half f (f base) ls)-f base)
    for n in List.range v.length do
      inspectFile cs ls (assignment n)
""".replace("VALUES",str(data))
    got=iter(execute(src,where,build))
    valid=[]
    for n in range(256):
        f=[(n>>x)&1 for x in range(8)]
        ok=all((f[x]+f[x^i^j]-f[x^i]-f[x^j])%2==0
               for x,i,j in product(range(8),(1,2,4),(1,2,4)) if i!=j)
        assert next(got)==str(ok).lower()
        if ok:
            valid.append(n)
    assert len(valid)==16
    count=0
    for v in data:
        assert next(got)=="true"
        count+=verify(got,v,1)
    assert next(got,None) is None and count<1000000
    print("256 parity checks, 16 possible, five explicit compilers",count,"independent DP cells")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="parity-tests-") as folder:
        run(Path(folder))
