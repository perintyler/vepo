"""Independent transcript unions and large powers without tuple expansion."""
from itertools import combinations, product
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
        compile_unit("PowerDecision")
        compile_unit("TripleMenu")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def run(where,build=True):
    src="""import PowerDecision
import TripleMenu
open Occupancy.Marginal Occupancy.Hall.Seed.Powers
open Occupancy.Marginal.Stop.Many
#eval do
  for mask in List.range 64 do
    for n in List.range 4 do
      IO.println (fast [0,1,2] (fun i => [0,1].filter (fun x => mask.testBit (2*i+x))) n 2 3)
  for n in [0,1,2,1000] do
    IO.println (fast Triple.allCases (fun i => report (Triple.words i)) n 2 3)
"""
    expected=[]
    for mask in range(64):
        rows=[[x for x in range(2) if (mask>>(i*2+x))&1] for i in range(3)]
        for n in range(4):
            sets=[set(product(row,repeat=n)) for row in rows]
            expected.append(all(2*sum(map(len,sub))<=3*len(set().union(*sub))
                                for k in range(4) for sub in combinations(sets,k)))
    expected.extend(6*40**n<=3*60**n for n in [0,1,2,1000])
    assert execute(src,where,build)==[str(b).lower() for b in expected]
    print("explicit union controls",256,"triple",expected[-4:])

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="power-") as folder:
        run(Path(folder))
