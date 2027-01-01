"""Test the intercept criterion and a three-state obstruction to singleton tests."""
from fiber_control import product,rank,relations,local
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
        compile_unit("FiberMaximum")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def aug(rows):
    return rank([(1,)+s for s in rows])

def anchored(schedules,fs):
    return any(aug(f)==aug(schedules) for f in fs)

def price(fs,tests):
    return rank([[int((t[x] if b else -1)==v)
                  for b,ts in zip(s,tests,strict=True) for t in ts for v in (-1,0,1)]
                 for x,f in enumerate(fs) for s in f])

def compare(schedules,fs,tests):
    return price([schedules]*len(fs),tests),price(fs,tests)

def run(where,build=True):
    schedules=list(product(range(2),repeat=2))
    total=ok=0
    for fs in relations(schedules):
        total+=1
        selectors=[tuple(int(f==g) for f in fs) for g in fs]
        full,part=compare(schedules,fs,[selectors]*2)
        assert (full==part)==(local(schedules,fs) and anchored(schedules,fs))
        ok+=full==part
    fs=[[(1,0),(0,1)],[(1,0),(1,1)]]
    assert compare(schedules[1:],fs,[[(0,1)]]*2)==(5,4)
    assert compare([(0,),(1,)], [[(0,),(1,)],[(1,)]],[[(0,1)]])==(3,3)
    a,b,c,d,e,f=[tuple(map(int,w)) for w in ("100","010","001","110","101","011")]
    schedules=[a,b,c,d,e,f]
    fs=[[a,b,c],[d,b,c],[d,e,f]]
    assert local(schedules,fs) and not anchored(schedules,fs)
    n=0
    for u in product(list(product(range(2),repeat=3)),repeat=3):
        full,part=compare(schedules,fs,[[t] for t in u])
        assert full==part
        n+=1
    loss=compare(schedules,fs,[[a,c],[c],[c]])
    assert loss==(8,7),loss
    src="""import FiberMaximum
open Shared.Schedule
#eval do
  for s in [false,true] do
    IO.println ((pattern [fun b : Bool => b, fun b => !b] s).map
      fun (b : Bool) => if b then 1 else 0)
"""
    assert [json.loads(s) for s in execute(src,where,build)]==[[0,1],[1,0]]
    print("relations",total,"no loss",ok,"singletons missed",n,"two tests witness",loss)

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="fiber-tags-") as folder:
        run(Path(folder))
