"""Confirm the gap between two and three seed entries."""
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
        compile_unit("SeedCounter")
        compile_unit("SeedCheck")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def run(where,build=True):
    src="""import SeedCounter
import SeedCheck
open Occupancy.Marginal Occupancy.Hall.Seed
#eval do
  for l in [one,two] do
    IO.println (gain l 3)
    for z in [false,true] do
      for x in l do
        IO.println (guess [x] z).1
  IO.println (check [false,true] (fun i => report (if i then one else two)) 2 3)
"""
    rows=execute(src,where,build)
    assert rows[-1]=="true"
    for i,goal in enumerate((78,152)):
        assert int(rows[11*i])==goal
        assert sum(int(v)==goal for v in rows[11*i+1:11*i+11])==7
    # Binary labels suffice since the bands are disjoint.
    def outcome(n):
        for l in product((0,1),repeat=n):
            if all(3*(2*n+3*l.count(i))>=10*n for i in (0,1)):
                return True
        return False
    assert [outcome(i) for i in range(1,5)]==[False,True,False,True]
    print("anonymous two yes, three no, indexed three yes")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="seed-index-") as folder:
        run(Path(folder))
