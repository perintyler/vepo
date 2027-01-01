"""Reduced denominators from explicit integer conditional frequencies."""
from collections import Counter
from fractions import Fraction
from itertools import product
from math import lcm
from pathlib import Path
import os
import re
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
        compile_unit("RestoreJoint")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def run(where,build=True):
    src="""import RestoreJoint
open Occupancy.Hall.Seed Occupancy.Posterior.Restore
#eval do
  for l in [[],[0],[0,0,1,2,3],[0,0,1,1],[0,0,1],[0,1,2,2]] do
    for n in List.range 4 do
      IO.println (cost [l] (Powers.words id n) (List.map (fun x : Nat => x/2)))
"""
    expected=[]
    for l in [[],[0],[0,0,1,2,3],[0,0,1,1],[0,0,1],[0,1,2,2]]:
        for n in range(4):
            key=lambda w:tuple(x//2 for x in w)
            words=Counter(product(l,repeat=n))
            blocks=Counter(map(key,product(l,repeat=n)))
            expected.append(lcm(*(Fraction(v,blocks[key(w)]).denominator for w,v in words.items())))
    assert list(map(int,execute(src,where,build)))==expected
    assert expected[8:12]==[1,6,36,216]
    print("joint seed controls",len(expected),"coprime",expected[8:12])

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="productcost-") as folder:
        run(Path(folder))
