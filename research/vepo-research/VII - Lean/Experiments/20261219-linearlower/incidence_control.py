"""Check relay capacity at the incidence bottleneck, boundary cases and DAG realization."""
from pathlib import Path
from itertools import product,combinations_with_replacement,combinations
import os
import re
import json
import tempfile
import subprocess
from history_control import extracted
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
        compile_unit("IncidenceFamily")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




from history_control import best

from rewire_control import distances

def acyclic(g):
    reach=distances(g)
    return all(i not in reach[j] for i,row in enumerate(g) for j in row)

def run(where,build=True):
    with tempfile.TemporaryDirectory(prefix="spare-history-") as folder:
        root,a,c=extracted(Path(folder))
    src="""
import IncidenceFamily
open Envelope.Rewire.Incidence.Plane
#eval do
  for p in [2,3,4,5,7] do
    IO.println ((List.range (p*p)).map fun i => (List.range p).map (pointID p i))
"""
    lines=iter(execute(src,where,build))
    for p in (2,3,4,5,7):
        n=p*p
        rows0=[set(r) for r in json.loads(next(lines))]
        assert rows0==[{p*x+(i//p*x+i%p)%p for x in range(p)} for i in range(n)]
        assert all(len(r)==p and max(r)<n for r in rows0)
        if p==4:
            assert len(rows0[0]&rows0[8])==2
            print("composite order violates thinness")
            continue
        assert all(len(r&s)<=1 for r,s in combinations(rows0,2))
        if p<=3:
            assert min(len(set.union(*g)) for g in combinations(rows0,p))>=p*(p+1)//2
        else:
            assert len(set.union(*rows0[:p]))>=p*(p+1)//2
        print("order",p,"base",3*n+1,"required extras",p*(p-1)//2,"sufficient",n)
        if p>3:
            continue
        cap=4*n+1
        ids=list(range(2*n+1))
        sources=set(range(1,n+1))
        targets=set(range(n+1,2*n+1))
        zero={(i,0) for i in sources}
        def by_source(d):
            return zero|{(i+1,d+i) for i in range(n)}|{
                (d+i,n+j+1) for i in range(n) for j in rows0[i]}
        def by_target(d):
            return zero|{(d+j,n+j+1) for j in range(n)}|{
                (i+1,d+j) for i in range(n) for j in rows0[i]}
        g,h,m=by_source(2*n+1),by_target(2*n+1),by_target(3*n+1)
        def rows(es):
            return [{y for x,y in es if x==i} for i in range(cap)]
        words=list(combinations_with_replacement(ids,2))
        ans=[best(distances(rows(g)),w) for w in words]
        def check_graph(es):
            u=rows(es)
            assert acyclic(u)
            t=distances(u)
            assert [best(t,w) for w in words]==ans
            for i in range(n):
                assert t[i+1][0]==1
                assert {j for j in range(n) if t[i+1].get(n+1+j)==2}==rows0[i]
            rich={x for x in range(2*n+1,cap) if len(u[x]&targets)>=2}
            lost={i for i in range(n) if not u[i+1]&rich}
            needed=set().union(*(rows0[i] for i in lost))
            used={x for x in range(2*n+1,cap) if u[x]}
            assert len(used)>=n-len(lost)+len(needed)
            if len(lost)==p:
                assert len(used)>=n+p*(p-1)//2
            return len(lost)
        current=g
        last=check_graph(g)
        assert last==0
        seen=False
        moves=0
        for q in (g|m,m,m|h,h):
            for e in sorted(current^q):
                current=current^{e}
                k=check_graph(current)
                seen|=k==p
                assert abs(k-last)<=1
                last=k
                moves+=1
        assert seen and last==n and current==h
        assert best(distances(rows(g-zero)),[1,2])!=best(distances(rows(h-zero)),[1,2]) or any(
            best(distances(rows(g-zero)),w)!=best(distances(rows(h-zero)),w) for w in words)
        print(moves,"moves, crossing and absent tie-breaker control passed")
    assert not list(lines)
    t={a:{a:0,root:1},c:{c:0,a:1,root:2}}
    assert observe(t,[a,c])==([c],a,None)
    print("native parent and maximal absence passed")


if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="incidence-") as folder:
        run(Path(folder))
