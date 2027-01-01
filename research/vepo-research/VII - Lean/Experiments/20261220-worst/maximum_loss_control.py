"""Check maximum loss and sharpness against three-indicator matrices."""
from fiber_tag_control import price,compare,product,relations,rank,aug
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
        compile_unit("DeficitSharp")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def value(fs):
    return sum(rank(f) for f in fs)+int(any(aug(f)>rank(f) for f in fs))

def witness(n):
    return [tuple(int(i==j) for i in range(n)) for j in range(1,n)] or [(1,)*n]

def run(where,build=True):
    schedules=list(product(range(2),repeat=2))
    total=attain=over=0
    for fs in relations(schedules):
        expected=(value([schedules]*2),value(fs))
        assert compare(schedules,fs,[witness(2)]*2)==expected
        want=expected[0]-expected[1]
        over+=sum(aug(schedules)-aug(f) for f in fs)>want
        for t,u in product(schedules,repeat=2):
            full,part=compare(schedules,fs,[[t],[u]])
            assert full-part<=want
            total+=1
            attain+=full-part==want
    assert value([])==price([],[[()]])==0
    cases=0
    for n in range(1,5):
        all_s=[(0,),(1,)]
        fs=[all_s]+[[(0,)]]*(n-1)
        assert compare(all_s,fs,[witness(n)])==(n+1,2)
        for size in range(1,max(1,n-1)):
            for ts in product(list(product(range(2),repeat=n)),repeat=size):
                full,part=compare(all_s,fs,[ts])
                assert part==2 and full-part<n-1
                cases+=1
    src="""import DeficitSharp
open Shared.Schedule Shared.Schedule.Deficit
#eval do
  for x in [false,true] do
    for b in [false,true] do
      IO.println ((outputs (gate,[fun y : Bool => y])).map
        fun (f : Bool × Bool → Rat) => if f (x,b)=1 then 1 else 0)
"""
    assert [json.loads(s) for s in execute(src,where,build)]==[[1,0,0],[0,1,0],[1,0,0],[0,0,1]]
    print("assignments",total,"attained",attain,"overcounted relations",over,"below bound",cases)

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="maximum-") as folder:
        run(Path(folder))
