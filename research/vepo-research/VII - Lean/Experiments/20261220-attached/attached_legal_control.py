"""Cross-check the attached construction with independent edge lists."""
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
        compile_unit("Attached")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()





def layout(B,s,a):
    t=B+s
    p={B:[a]}
    for z in range(B+1,t+s+1):
        p[z]=[z-1]
    p[t+s+1]=[a,t+s]
    for i in (0,1):
        p[t+s+2+i]=[i,t]
    return p


def run(where,build=True):
    src="""import Attached
open Envelope Envelope.Attached
#eval do
  for B in [3,10,20] do
    for s in List.range 8 do
      for a in List.range 2 do
        let e := wired (fun i => i<2) B s a
        IO.println ((List.range' B (2*s+4)).map e.parents)
"""
    got=iter(execute(src,where,build))
    cases=0
    for B,s,a in product((3,10,20),range(8),range(2)):
        p=layout(B,s,a)
        assert json.loads(next(got))==list(p.values())
        assert all(1<=len(xs)<=2 and max(xs)<z for z,xs in p.items())
        p[B]=[]
        assert any(not v for v in p.values())
        cases+=1
    assert next(got,None) is None
    print(cases,"live ranked layouts, detached controls detected")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="attached-1-") as folder:
        run(Path(folder))
