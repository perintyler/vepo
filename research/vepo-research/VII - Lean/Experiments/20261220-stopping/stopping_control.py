"""Enumerate finite decision trees and compare a stopped example with Lean."""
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
        compile_unit("StopHorizon")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def run(where,build=True):
    # Reachable length-two histories use 0 (common), 1 and 2 (distinct tails).
    # 3 initial choices, 3 choices at each singleton and 2 at each reached leaf.
    events=equal=0
    for tree in product(*([range(3)]*4+[range(2)]*7)):
        def simulate(x,y):
            if tree[0]!=2:
                return tree[0],0
            if tree[1+x]!=2:
                return tree[1+x],1
            i=[0,1,2,3,4,6,8].index(3*x+y)
            return tree[4+i],2
        for common in (0,1,2):
            for rare in (0,1,2):
                t=common+rare
                if not t:
                    continue
                a,b=[list(map(lambda p: simulate(*p),product([0]*common+[tag]*rare,repeat=2)))
                     for tag in (1,2)]
                u=sum(v==0 for v,_ in a)+sum(v==1 for v,_ in b)-t*t
                w=min(sum(c for _,c in a),sum(c for _,c in b))
                assert t*u<=rare*w
                equal+=int(0<t*u==rare*w)
                events+=1
    assert equal
    src="""import StopHorizon
open Occupancy.Marginal.Stop
def f (xs : List Nat) : Option Nat := xs.find? (· != 0)
#eval do
  for i in List.range 6 do
    IO.println (cost [0,0,1] i f [])
  IO.println (run f [] [0,0,1,2]).2
"""
    assert list(map(int,execute(src,where,build)))==[3*(3**i-2**i) for i in range(6)]+[3]
    print("trees with weights",events,"positive equalities",equal)

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="stopping-") as folder:
        run(Path(folder))
