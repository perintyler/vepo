"""Compute short sample risks and exact second moments using independent enumeration."""
from marginal_control import product,Counter,gain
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
        compile_unit("MeanReport")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def run(where,build=True):
    cases=zero=wrong=0
    for xs in [[1],[0,0,0],[0,0,1],[0,1,2],[0,0,0,1],[0,0,1,1,1]]:
        t=len(xs)
        for b in range(5):
            w=[(t-xs.count(x))**b for x in xs]
            s=gain(xs,b)
            assert sum(w)==s
            q=sum(x*x for x in w)
            assert q<=s*s
            for n in range(1,6):
                errs=[t*sum(l)-s*n for l in product(w,repeat=n)]
                assert sum(errs)==0 and sum(e*e for e in errs)==n*t**n*(t*q-s*s)
                bad=sum(4*abs(e)>s*n for e in errs)
                if 48*(t*q-s*s)<=n*s*s:
                    assert 3*bad<=t**n
                wrong+=3*bad>t**n
                zero+=s==0
                cases+=1
    assert zero and wrong
    src="""import MeanReport
open Occupancy.Marginal Occupancy.Marginal.Mean
#eval do
  for b in [0,1,2,10] do
    let l := report [0,0,0,1]
    let y := estimate 4 b 4 l ()
    IO.println [y.1,y.2]
"""
    assert [json.loads(s) for s in execute(src,where,build)]==[[4*gain([0,0,0,1],b),4] for b in [0,1,2,10]]
    print("moment cases",cases,"zero target",zero,"insufficient small budgets",wrong)

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="mean-") as folder:
        run(Path(folder))
