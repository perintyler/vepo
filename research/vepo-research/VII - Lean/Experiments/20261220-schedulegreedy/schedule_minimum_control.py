"""Test greedy bounds, exact savings, and Boolean witnesses preserving group sizes."""
import os
from itertools import product
import re
import json
import subprocess
import tempfile
from pathlib import Path
from schedule_cover_control import packed,eligible,rank,span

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
        compile_unit("ScheduleMinimum")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def greedy(bs):
    selected=[]
    for a,t in sorted(bs,key=lambda b:-rank(b[1])):
        if not span([m for m,_ in selected],a):
            selected.append((a,t))
    return selected

def check(bs):
    weights=[rank(ts) for _,ts in bs]
    chosen=greedy(bs)
    r=sum(rank(ts) for _,ts in chosen)
    full=rank(packed(bs))
    assert r<=full and (r==full)==all(eligible(chosen,b) for b in bs)
    assert r==sum(rank([m for (m,_),w in zip(bs,weights) if w>=k]) for k in range(1,max(weights)+1))
    assert r==max(sum(w*b for w,b in zip(weights,s)) for s in product(range(2),repeat=len(bs))
                  if rank([m for (m,_),b in zip(bs,s) if b])==sum(s))
    one=(1,1,1)
    stock=[one]
    for _,ts in bs:
        for f in ts:
            if not span(stock,f):
                stock.append(f)
    alt=[]
    for (m,old),k in zip(bs,weights):
        new=stock[:k]+[one]*(len(old)-k)
        assert rank(new)==k and len(new)==len(old)
        alt.append((m,new))
    assert rank(packed(alt))==r
    return r,full

def run(where,build=True):
    one=(1,1,1)
    p=(1,0,0)
    q=(0,1,0)
    tests=[[one,one],[one,p],[one,q],[one,p,q]]
    total=strict=0
    for a,b in product(product(range(2),repeat=3),repeat=2):
        for l,r in product(tests,repeat=2):
            low,full=check([(one,[one]),(a,l),(b,r)])
            total+=1
            strict+=low<full
    assert check([(one,[one]),(p,[one,p]),(p,[one,q])])==(3,4)
    src="""import ScheduleMinimum
open Shared.Schedule
#eval do
  for n in List.range 4 do
    IO.println ((refill n [fun b : Bool => b]).map fun (t : Bool → Bool) => (t false).toNat)
"""
    assert [json.loads(s) for s in execute(src,where,build)]==[[0],[0],[0,1],[0,1,1]]
    assert total==1024 and strict>0
    print("two groups",total,"strict over minimum",strict,"rank and length preserved")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="schedule-greedy-") as folder:
        run(Path(folder))
