"""Complete truth tables through four bits and a rational-output control."""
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
        compile_unit("InfluenceLink")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def data(n,v):
    cs=v.copy()
    flips=[]
    for i in range(n):
        bit=1<<i
        flips.append(sum(a!=v[j-bit] for j,a in enumerate(v) if j&bit))
        for j in range(len(cs)):
            if j&bit:
                cs[j]-=cs[j-bit]
    degree=max([j.bit_count() for j,a in enumerate(cs) if a]+[0])
    active=sum(k>0 for k in flips)
    assert all(all(flips[i] for i in range(n) if j>>i&1) for j,a in enumerate(cs) if a)
    return [degree,active,sum(flips),min((k for k in flips if k),default=0)]

def table(n,t):
    return [t>>i&1 for i in range(1<<n)]

def run(where,build=True):
    best=[0]*5
    cases=[]
    total=0
    for n in range(5):
        for t in range(1<<(1<<n)):
            d,a,e,m=data(n,table(n,t))
            assert a<=d*(1<<max(0,d-1)) and 2*e<=d*(1<<n)
            assert not a or m*(1<<d)>=1<<n
            if n<=3 and (t<4 or t%23==0):
                cases.append((n,t))
            if a>best[d]:
                best[d]=a
                cases.append((n,t))
            total+=1
    assert total==65814 and best==[0,1,4,4,4]
    assert data(2,[0,1,1,2])==[1,2,4,2]
    src="""import InfluenceLink
open Multilinear Multilinear.Influence
def bitIndex : Word → Nat
  | [] => 0
  | b::x => b.toNat+2*bitIndex x
def tab (t : Nat) (x : Word) : Rat := ((t.testBit (bitIndex x)).toNat : Rat)
#eval do
  for (n,t) in ("""+str(cases)+""" : List (Nat × Nat)) do
    IO.println [tally (active n (tab t)) n,edges n (tab t) n]
"""
    assert [json.loads(s) for s in execute(src,where,build)]==[
        data(n,table(n,t))[1:3] for n,t in cases]
    print("tables",total,"max relevant at exact degrees 0 through 4",best,"Lean checks",len(cases))

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="influence-") as folder:
        run(Path(folder))
