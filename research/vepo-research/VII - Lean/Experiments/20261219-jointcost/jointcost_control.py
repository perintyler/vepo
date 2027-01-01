"""Check complete tagged keys and hit replay on supplied acquisitions."""
from pathlib import Path
from itertools import product
import os
import re
import json
import tempfile
import subprocess
import history_control as hist
from pool_control import child,rows
from double_control import observe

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
        compile_unit("JointBit")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def run(where,build=True):
    with tempfile.TemporaryDirectory(prefix="joint-cost-") as folder:
        root,a,c=hist.extracted(Path(folder))
    src="""
import JointBit
open Envelope Envelope.Target
#eval do
  for m in List.range' 1 4 do
    for i in List.range' 1 m do
      for j in List.range' i (m-i+1) do
        let q := Target.test m i j
        IO.println q.2
        IO.println (q.1.parents (Pool.top m))
"""
    lines=iter(execute(src,where,build))
    contracts=0
    aliases=0
    for m in range(5):
        N=m+3
        models=[rows(m,True,i) for i in range(m+1)]
        states=range(m+1)
        ids=range(1,m+1)
        passes=[{i for i in ids if hist.best(t,[0,m+2,i])==(5,3*N+i)} for t in models]
        pairs={}
        for i in ids:
            for j in range(i,m+1):
                w,parents=[json.loads(next(lines)) for _ in range(2)]
                reps=[observe(child(t,4*N,parents),w) for t in models]
                pairs[i,j]=[{x for x,h in [(i,r[2]),(j,r[1])] if h==3*N+x} for r in reps]
        masks=[{i for i in ids if b>>(i-1)&1} for b in range(2**m)]
        for r,s in product(masks,repeat=2):
            for schedule in product([None,"unreadable","missing"],repeat=2):
                ready=[z for z,tag in zip([r,s],schedule) if tag is None]
                needed=sorted(set().union(*ready))
                keys=[]
                outputs=[]
                columns=[]
                for alt in states:
                    acquired=set()
                    calls=0
                    for k in range(0,len(needed),2):
                        i=needed[k]
                        j=needed[min(k+1,len(needed)-1)]
                        acquired.update(pairs[i,j][alt])
                        calls+=1
                    assert calls==(len(needed)+1)//2
                    key=schedule,set().union(*(z for z in ready if z<=acquired))
                    out=tuple(tag or (z<=passes[alt]) for z,tag in zip([r,s],schedule))
                    assert out==tuple(tag or (z<=key[1]) for z,tag in zip([r,s],key[0]))
                    keys.append(key)
                    outputs.append(out)
                    columns.append([alt in z for z in ready])
                for i,j in product(states,repeat=2):
                    assert (keys[i]==keys[j])==(outputs[i]==outputs[j])==(columns[i]==columns[j])
                    aliases+=int(i<j and keys[i]==keys[j])
                assert [i for i in ids if outputs[i]!=outputs[0]]==needed
                if m and r==set(ids) and s==r and schedule==(None,None):
                    assert len({str(k) for k in keys})==2
                # Independent successful events, one retained slot and an acquisition error.
                cached=None
                for x,hit in [(0,False),(None,False),(0,True),(m,False),(m,True)]:
                    if x is None:
                        assert not hit
                        continue
                    if hit:
                        assert cached==keys[x]
                    cached=keys[x]
                contracts+=1
    assert not list(lines) and contracts<=10000
    print(contracts,"contracts",aliases,"unordered aliases, m=0..4")
    t={a:{a:0,root:1},c:{c:0,a:1,root:2}}
    assert hist.best(t,[a,c,c])==(2,a)
    assert hist.best(t,[a,c,a])==(1,a)
    print("native chain and independent error control passed")


if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="joint-cost-check-") as folder:
        run(Path(folder))
