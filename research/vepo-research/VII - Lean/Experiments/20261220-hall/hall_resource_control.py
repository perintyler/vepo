"""Enumerate all assignments independently of the Lean subset test."""
from itertools import product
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
        compile_unit("HallTest")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def run(where,build=True):
    src="""import HallTest
open Occupancy.Hall
#eval do
  for r in List.range 64 do
    for a in List.range 5 do
      for b in List.range 5 do
        IO.println (test [0,1] (fun i x => r.testBit (3*i+x))
          (fun i => (if i=0 then (a:Int) else b)-1) [0,1,2])
"""
    expected=[]
    for r in range(64):
        options=[]
        for pick in product((-1,0,1),repeat=3):
            options.append([sum(j==i and ((r>>(3*i+x))&1) for x,j in enumerate(pick))
                            for i in range(2)])
        for a,b in product(range(-1,4),repeat=2):
            expected.append(any(x>=a and y>=b for x,y in options))
    assert execute(src,where,build)==[str(x).lower() for x in expected]
    print("Hall tests",len(expected),"possible",sum(expected))

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="hall-") as folder:
        run(Path(folder))
