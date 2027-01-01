"""Compare faithful graph realizations and table series against finite components."""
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
        compile_unit("MetricCriterion")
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
import MetricCriterion
open Envelope Envelope.Rewire Envelope.Rewire.Geometry
def sample (x y : Nat) : Winners.Table := fun i j =>
  if i=j then some 0 else if j<2 then some 1 else
    let d := if i=0 then x else y
    if d=5 then none else some d
def shown (T : Winners.Table) : Word := [0,1].map fun i => (T i 2).getD 5
#eval do
  for i in List.range 2 do IO.println ((List.range 5).map (slot 3 i))
  for x in [1,2,3,4,5] do
    for y in [1,2,3,4,5] do
      let T := sample 1 1
      let U := roof T (sample x y)
      IO.println (shown U)
      for n in List.range 4 do IO.println (shown (prune [0,1] T U n))
      for n in List.range 6 do IO.println (shown (level T U n))
"""
    lines=iter(execute(src,where,build))
    slots=[json.loads(next(lines)) for _ in range(2)]
    for x,y in product(range(1,6),repeat=2):
        assert json.loads(next(lines))==[x,y]
        for n in range(4):
            assert json.loads(next(lines))==[5 if d==5 and n>2 else 1 for d in (x,y)]
        for n in range(6):
            assert json.loads(next(lines))==[5 if d==5 else max(1,min(n,d)) for d in (x,y)]
    assert not list(lines)
    inf=99
    words=[w for n in range(2,11) for w in combinations_with_replacement((0,1),n)]
    def profile(t):
        scores=tuple(best(t,w) for w in words)
        marks=frozenset((i,s[1],t[i][s[1]]) for w,s in zip(words,scores) if s for i in w)
        return scores,marks
    def table(r,s,x,y):
        return {i:{j:d for j,d in enumerate(row) if d<inf}
                for i,row in enumerate(((0,r,x),(s,0,y)))}
    def graph(t):
        g=[set() for _ in range(15)]
        for i in range(2):
            for v,z in zip(slots[i],slots[i][1:]):
                g[v].add(z)
            for j,d in t[i].items():
                if d:
                    g[slots[i][d-1]].add(j)
        return g
    total=valid=pairs=blocked=0
    for r,s in product((1,2,inf),repeat=2):
        states={}
        for x,y in product((1,2,3,4,inf),repeat=2):
            t=table(r,s,x,y)
            g=graph(t)
            near=distances(g)
            same=all({k:d for k,d in near[i].items() if k<3}==t[i] for i in (0,1))
            assert same==(x<=r+y and y<=s+x)
            total+=1
            if not same:
                continue
            valid+=1
            assert acyclic(g)==(inf in (r,s))
            states[x,y]=profile(t)
            assert profile(near)==states[x,y]
        for p in states:
            seen={p}
            queue=[p]
            for k in queue:
                for z in states:
                    if z not in seen and states[z][0]==states[k][0] and (z[0]==k[0] or z[1]==k[1]):
                        queue.append(z)
                        seen.add(z)
            for q in states:
                ok=states[p]==states[q]
                agree=inf in (r,s) or (inf in p)==(inf in q)
                assert (q in seen)==(ok and agree)
                pairs+=1
                blocked+=ok and not agree
        if r==s==1:
            assert states[1,1]==states[4,4]==states[inf,inf]
            assert (1,4) not in states and (4,1) not in states
    assert total+pairs<10000 and blocked>0
    print(total,"tables",valid,"realizable",pairs,"ordered pairs",blocked,"SCC obstructions")
    t={a:{a:0,root:1},c:{c:0,a:1,root:2}}
    assert observe(t,[a,c])==([c],a,None)
    print("native parent and maximal absence passed")


if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="metric-") as folder:
        run(Path(folder))
