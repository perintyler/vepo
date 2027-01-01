"""Independent exact checks of integer exterior products and count caps."""
from contextlib import redirect_stdout
from io import StringIO
from ast import literal_eval
from math import isqrt,prod
from pathlib import Path
import json
import os
import re
import subprocess
import tempfile
from kernel_fixture import fixture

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
        compile_unit("HistoryDiameter")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def native():
    out=StringIO()
    with tempfile.TemporaryDirectory(prefix="cap-parents-") as folder, redirect_stdout(out):
        fixture(Path(folder))
    answers=[]
    for line in out.getvalue().splitlines():
        if line.startswith(("BFS","boundary","Composed","vepo ")):
            print(line)
        if line.startswith("BFS"):
            answers.append([[k or 0 for k in row] for row in literal_eval(line.split(" ",2)[2])])
    assert len(answers)==2
    return answers[1]


def run(where,build=True):
    matrix=native()
    src="""
import HistoryDiameter
open Exterior Envelope
def entry (n i j : Nat) : Int := Int.ofNat (n / 3^(3*i+j) % 3) - 1
def rows3 (n : Nat) := (List.range 3).map (entry n)
#eval do
  for n in List.range 19683 do
    IO.println [det 3 (rows3 n), product 3 (rows3 n)]
#eval [det 0 [], det 4 (basis 4),det 4 (List.replicate 4 (unit 2))]
#eval do
  for i in List.range 17 do IO.println (Diameter.cutoff i 3)
def nativeRows : List (List Nat) := """+str(matrix)+"""
#eval (nativeRows.map fun r => r.max?.getD 0)
#eval [Diameter.cutoff 4 3, Kernel.volume 2, Kernel.volume 4, Kernel.volume 16]
"""
    answers=iter(execute(src,where,build))
    zeros=equalities=0
    for index in range(3**9):
        vals=[(index//(3**j))%3-1 for j in range(9)]
        a,b,c,d,e,f,g,h,i=vals
        val=a*(e*i-f*h)-b*(d*i-f*g)+c*(d*h-e*g)
        bound=prod(sum(x*x for x in vals[j:j+3]) for j in range(0,9,3))
        assert json.loads(next(answers))==[val,bound] and val*val<=bound
        zeros+=not val
        equalities+=val*val==bound and val!=0
    assert json.loads(next(answers))==[1,1,0]
    caps=[int(next(answers)) for _ in range(17)]
    assert caps==[max(2,d*isqrt((9*d)**d)) for d in range(17)]
    assert json.loads(next(answers))==[3,3,3,3]
    cap,v2,v4,v16=json.loads(next(answers))
    assert 7==v2<=cap==caps[4] and v4==341<=caps[8]
    assert v16>2**64 and not list(answers)
    print("matrices",3**9,"singular",zeros,"nonzero equality",equalities)
    print("projection K=3, d=4",v2,cap,"d=8",v4,caps[8])
    # Force natural demand k on a single count and test incorrect coefficient-only bound.
    assert min(x for x in range(6) if 1*x>=5)==5>isqrt(1)
    # With negative demands, two opposing inequalities can force a half-integer.
    from fractions import Fraction
    test=lambda x: 2*x>=1 and -2*x>=-1
    assert test(Fraction(1,2)) and not any(map(test,range(5)))


if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="exterior-") as folder:
        run(Path(folder))

