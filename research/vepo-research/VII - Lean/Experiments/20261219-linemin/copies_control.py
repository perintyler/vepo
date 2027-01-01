"""Compare parallel file minima with direct Minkowski sums and actual LF prices."""
from pathlib import Path
from itertools import product
from alignment_control import search
from extreme_control import dist
import os
import re
import json
import tempfile
import subprocess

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
        compile_unit("CopyQuota")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def amount(u,v,t):
    if u%2 or v%2 or t%2:
        return None
    x,y,w=u//2,v//2,(u+v-t)//2
    return max(w,(max(abs(x),abs(y),abs(x-w),abs(y-w))+1)//2,
               (max(abs(x-y),-w)+2)//3)

def check_sums():
    _,_,forms=search()
    seen={(0,0,0)}
    for n in range(5):
        if n:
            assert len(seen)*len(forms)<=150000
            seen={(u+a,v+b,t+c) for u,v,t in seen for a,b,c in forms}
        predicted={(2*x,2*y,2*(x+y-w)) for x,y,w in product(
            range(-2*n,2*n+1),range(-2*n,2*n+1),range(-3*n,n+1))
            if amount(2*x,2*y,2*(x+y-w))<=n}
        assert predicted==seen
        print(n,"copies",len(seen),"tables")
    return seen

def run(where,build=True):
    seen=check_sums()
    cases=sorted(seen)[::11]+list(product(range(-2,3),repeat=3))
    cases.extend([(-4,4,0),(4,-4,0),(0,0,0),(0,0,2),(0,0,-2),(100,-88,46)])
    src="""import CopyQuota
open CutModel.Alignment CutModel.Copies
#eval do
  for p in (CASES : List Code) do
    match compile p with
    | none => IO.println "null"
    | some ts => IO.println (ts.map fun (t : CutModel.Records.Word) => t.map (fun (c : Option Nat) => c.getD 5))
""".replace("CASES","["+ ",".join(map(str,cases))+"]")
    symbols="ABCDGM"
    for c,s in zip(cases,execute(src,where,build),strict=True):
        ts=json.loads(s)
        if ts is None:
            assert amount(*c) is None
            continue
        assert len(ts)==amount(*c)
        assert all(len(t)<=8 for t in ts)
        targets=["".join(symbols[i] for i in t) for t in ts]
        v=[sum(dist(t,w) for t in targets) for w in ["AGB","AGDMM","CMMGB","CMMGDMM"]]
        assert tuple(x-v[0] for x in v[1:])==c
    print(len(cases),"compiler checks passed")
if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="parallel-copies-") as folder:
        run(Path(folder))
