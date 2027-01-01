"""Check peak relay counts, active routes and moment bounds on small biaffine planes."""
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
        compile_unit("PeakLabels")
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
import PeakLabels
open Envelope.Rewire.Incidence.Plane
#eval do
  for p in [2,3,5,7,11,17] do
    IO.println ((List.range (p*p)).map fun i => (List.range p).map (pointID p i))
"""
    lines=iter(execute(src,where,build))
    def read():
        return json.loads(next(lines))
    checked=0
    for p in (2,3,5,7,11,17):
        n=p*p
        table=[set(r) for r in read()]
        assert table==[{p*x+(i//p*x+i%p)%p for x in range(p)} for i in range(n)]
        assert set.union(*table)==set(range(n))
        if p<=3:
            samples=[s for k in range(n+1) for s in combinations(range(n),k)]
        else:
            samples=[]
            for t in range(1,p+1):
                for order in (range(n),(p*(i%p)+i//p for i in range(n))):
                    samples.append(list(order)[:t*p])
        for xs in samples:
            checked+=1
            a=len(xs)
            load=[0]*n
            for i in xs:
                for j in table[i]:
                    load[j]+=1
            y=sum(d>0 for d in load)
            weight=sum(load)
            square=sum(d*d for d in load)
            assert weight==a*p and square+a<=weight+a*a
            for t in range(1,p+1):
                assert 2*t*weight<=square+y*t*t
                if a==t*p and t*t<=p:
                    assert 2*t*n<=t*(n-a+y)+2*n
        print("order",p,"sampled",len(samples))
    assert not list(lines) and checked<10000
    print(checked,"moment and expansion cases passed")
    for p in (2,3):
        n=p*p
        table=[{p*x+(i//p*x+i%p)%p for x in range(p)} for i in range(n)]
        cap=4*n+1
        ids=list(range(2*n+1))
        sources=set(range(1,n+1))
        targets=set(range(n+1,2*n+1))
        zero={(i,0) for i in sources}
        def by_source(d):
            return zero|{(i+1,d+i) for i in range(n)}|{
                (d+i,n+j+1) for i in range(n) for j in table[i]}
        def by_target(d):
            return zero|{(d+j,n+j+1) for j in range(n)}|{
                (i+1,d+j) for i in range(n) for j in table[i]}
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
                assert {j for j in range(n) if t[i+1].get(n+1+j)==2}==table[i]
            rich={x for x in range(2*n+1,cap) if len(u[x]&targets)>=2}
            lost={i for i in range(n) if not u[i+1]&rich}
            needed=set().union(*(table[i] for i in lost))
            used={x for i in sources for x in u[i] if u[x]&targets}
            assert all(x>=2*n+1 for x in used)
            assert len(used)<=2*n
            if es==g or es==h:
                assert len(used)==n
            # Moving used IDs and adding an isolated cycle leaves the count unchanged.
            remap=lambda x:x if x<=2*n else x+6*n
            shifted={(remap(a),remap(b)) for a,b in es}|{(cap,cap+1),(cap+1,cap)}
            active={x for a,x in shifted if a in sources and any((x,b) in shifted for b in targets)}
            assert active=={remap(x) for x in used}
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
    t={a:{a:0,root:1},c:{c:0,a:1,root:2}}
    assert observe(t,[a,c])==([c],a,None)
    print("native parent and maximal absence passed")


if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="peaks-") as folder:
        run(Path(folder))
