"""Check a linear vertex bound by replaying switches and testing an unsafe overlap."""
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
        compile_unit("OverlapLaw")
        compile_unit("RewireHub")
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
import OverlapLaw
import RewireHub
open Envelope Envelope.Rewire
def two (n i : Nat) : Word := (List.range 2).filter fun j => decide (n/2^(i*2+j)%2=1)
#eval do
  for u in [false,true] do
    IO.println ((List.range 15).map (Linear.Overlap.parents u))
  for n in List.range 16 do
    IO.println ((List.range 2).map (two n))
    for ids in [[],[0],[0,1]] do
      for j in List.range 2 do
        IO.println (ids.filter fun i => (List.range 2).any (Planner.hit ids 2 (two n) i j))
"""
    lines=iter(execute(src,where,build))
    def read():
        return json.loads(next(lines))
    def edge(rows):
        return frozenset((i,j) for i,s in enumerate(rows) for j in s)
    def rows(g,b):
        return [[j for x,j in g if x==i] for i in range(b)]
    def probes(ids):
        return [s for n in range(2,8) for s in combinations_with_replacement(ids,n)]
    def info(g,ids,b):
        t=distances(rows(g,b))
        ws=probes(ids)
        ans=tuple(best(t,s) for s in ws)
        marks=frozenset((i,v[1],t[i][v[1]]) for s,v in zip(ws,ans) if v for i in s)
        return ans,marks
    def layer(g,d,entries,exits):
        return frozenset((s,t) for i,j in g
            for s in ([i+d,i] if i in entries else [i+d])
            for t in ([j+d,j] if j in exits else [j+d]))
    total=steps=dagpairs=0
    def replay(g,h,ids,b):
        nonlocal total,steps,dagpairs
        total+=1
        ans,marks=info(g,ids,b)
        assert (ans,marks)==info(h,ids,b)
        dag=acyclic(rows(g,b)) and acyclic(rows(h,b))
        dagpairs+=dag
        current=g
        def to(q):
            nonlocal current,steps
            assert current<=q or q<=current
            for e in sorted(current^q):
                current=current^{e}
                steps+=1
                assert all(0<=z<4*b for z in e)
                assert not dag or acyclic(rows(current,4*b))
                assert info(current,ids,4*b)==(ans,marks)
            assert current==q
        labels=set(range(b))
        old=layer(g,b,ids,labels)
        new=layer(h,2*b,ids,labels)
        to(g|old)
        to(old)
        def frame(p,q):
            return layer(g,b,ids,p)|layer(h,2*b,ids,q)
        to(frame(labels,set()))
        for j in range(b):
            p=set(range(j+1,b))
            q=set(range(j))
            temp=layer(g,3*b,{i for i,x,d in marks if x==j},{j})
            to(frame(p|{j},q)|temp)
            to(frame(p,q)|temp)
            to(frame(p,q|{j})|temp)
            to(frame(p,q|{j}))
        to(new)
        to(h|new)
        to(h)
    replay(frozenset(),frozenset(),[],0)
    g,h=edge(read()),edge(read())
    ids=[5,6,7,8]
    for p in (g,h):
        assert acyclic(rows(p,15))
        t=distances(rows(p,15))
        assert best(t,[5,6])==(4,0) and best(t,[7,8]) is None
    mixed=layer(g,15,ids,range(15))|layer(h,30,ids,range(15))
    assert acyclic(rows(mixed,45))
    assert best(distances(rows(mixed,45)),[7,8])==(4,0)
    replay(g,h,ids,15)
    print("overlap changed absence to (4,0), staged transfer passed")
    groups={}
    for n in range(16):
        g=edge(read())
        assert g=={(i,j) for i,j in product(range(2),repeat=2) if n>>(2*i+j)&1}
        for ids in ((),(0,),(0,1)):
            ans,marks=info(g,ids,2)
            for j in range(2):
                assert set(read())=={i for i,y,d in marks if y==j}
            groups.setdefault((ids,marks),[]).append(g)
    assert not list(lines)
    for (ids,_),graphs in groups.items():
        for g,h in combinations(graphs,2):
            replay(g,h,ids,2)
    assert total<10000 and dagpairs>1
    print(total,"endpoint pairs",dagpairs,"DAG pairs",steps,"individual toggles passed")
    t={a:{a:0,root:1},c:{c:0,a:1,root:2}}
    assert observe(t,[a,c])==([c],a,None)
    print("native parent and maximal absence passed")


if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="linear-") as folder:
        run(Path(folder))
