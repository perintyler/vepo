"""Small complete target tables, independent decision-tree optimization and fresh ties."""
from pathlib import Path
from itertools import product
from functools import cache
import os
import re
import json
import tempfile
import subprocess
from history_control import best,extracted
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
        compile_unit("TargetOptimum")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def solve(outputs,checks):
    @cache
    def cost(states):
        if len({outputs[i] for i in states})==1:
            return 0
        options=[]
        for check in checks:
            parts={}
            for i in states:
                parts.setdefault(check[i],[]).append(i)
            if len(parts)>1:
                options.append(1+max(cost(tuple(s)) for s in parts.values()))
        return min(options)
    return cost(tuple(range(len(outputs))))


def root_tie(t,m,root):
    t=child(t,root,[])
    counter=4*(m+3)+1
    word=[]
    for x,d in ((0,2),(m+2,3),(1,3)):
        v=root
        for _ in range(d-1):
            t=child(t,counter,[v])
            v=counter
            counter+=1
        t=child(t,counter,[v,x])
        word.append(counter)
        counter+=1
    return best(t,word)


def run(where,build=True):
    with tempfile.TemporaryDirectory(prefix="target-history-") as folder:
        root,a,c=extracted(Path(folder))
    src="""
import TargetOptimum
open Envelope Envelope.Target
#eval do
  for m in List.range' 1 5 do
    for i in List.range' 1 m do
      for j in List.range' i (m-i+1) do
        let q := Target.test m i j
        IO.println q.2
        IO.println (q.1.parents (Pool.top m))
"""
    lines=iter(execute(src,where,build))
    tables=0
    ties=0
    for m in range(6):
        models=[rows(m,True,i) for i in range(m+1)]
        tests=[]
        N=m+3
        for i in range(1,m+1):
            for j in range(i,m+1):
                word,parents=[json.loads(next(lines)) for _ in range(2)]
                r=[observe(child(t,4*N,parents),word) for t in models]
                checks=[(x,y) for _,x,y in r]
                assert [k for k,z in enumerate(checks) if z!=checks[0]]==sorted({i,j})
                tests.append(checks)
        if m:
            for alt,t in enumerate(models):
                assert root_tie(t,m,3*N)==(8,3*N)
                assert root_tie(t,m,4*N)==(8,3*N+(m+1 if alt==1 else 1))
                ties+=2
        for F in product(range(3),repeat=m+1):
            active=sum(x!=F[0] for x in F)
            assert solve(F,tests)==(active+1)//2
            tables+=1
    assert not list(lines)
    print(tables,"ternary target tables m=0..5,",ties,"interleaved and late ties")
    t={a:{a:0,root:1},c:{c:0,a:1,root:2}}
    assert observe(t,[a,c])==([c],a,None)
    assert observe(t,[c,c])==([c],c,None)
    print("independent ordered native chain and duplicate controls passed")


if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="target-check-") as folder:
        run(Path(folder))
