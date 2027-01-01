"""Exact endpoint, variance and sample calculations for bounded scores."""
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
        compile_unit("RatioZero")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def patterns(t,k):
    if not t:
        yield ()
    for m in range(1,min(k,t)+1):
        for part in patterns(t-m,m):
            yield (m,)+part

def run(where,build=True):
    total=zero=enumerated=0
    for t in range(2,16):
        for k in range(1,t):
            for b in range(7):
                a,c=(t-k)**b,(t-1)**b
                vals=[]
                for counts in patterns(t,k):
                    weights=[(t-x)**b for x in counts for _ in range(x)]
                    s=sum(weights)
                    variance=t*sum(y*y for y in weights)-s*s
                    assert 4*a*c*variance<=(c-a)**2*s*s
                    vals.append(s)
                    total+=1
                    if t<=5 and 12*(c-a)**2<=3*a*c:
                        bad=sum(4*abs(t*sum(l)-3*s)>3*s for l in product(weights,repeat=3))
                        assert 3*bad<=t**3
                        enumerated+=1
                if t%k==0:
                    assert min(vals)==t*a and max(vals)==t*c
                    assert (3*max(vals)<=5*min(vals))==(3*c<=5*a)
                    zero+=3*c<=5*a
    assert 3*5==5*3
    src="""import RatioZero
open Occupancy.Marginal Occupancy.Marginal.Mean.Ratio
#eval do
  for k in [1,2,3,6] do
    IO.println (gain (blocks k (6/k)) 4)
"""
    assert list(map(int,execute(src,where,build)))==[6*(6-k)**4 for k in (1,2,3,6)]
    print("bounded laws",total,"zero-draw endpoints",zero,"short samples",enumerated)

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="bounds-") as folder:
        run(Path(folder))
