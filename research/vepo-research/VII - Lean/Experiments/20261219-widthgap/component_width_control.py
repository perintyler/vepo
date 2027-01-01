"""Compare component widths to direct bounded table paths and single-edge paths."""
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
        compile_unit("MetricGapGraph")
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
import MetricGapGraph
open Envelope Envelope.Rewire.Geometry.Width
#eval do
  for m in List.range 9 do
    for u in [true,false] do
      IO.println ((List.range (m+1)).map (Gap.parents m u))
      IO.println ((List.range m).map fun i =>
        (List.range (m+1)).map fun j => (Gap.costs m u i j).getD 99)
      IO.println ((List.range m).map fun i =>
        (block ((List.range m)++(List.range m)) (Gap.costs m u) i m).length)
"""
    lines=iter(execute(src,where,build))
    def read():
        return json.loads(next(lines))
    scenarios=0
    for m in range(9):
        words=[w for n in range(2,5) for w in combinations_with_replacement(range(m),n)]
        def answers(t):
            return [best(t,w) for w in words]
        for b in (True,False):
            g=read()
            t=distances(g)
            assert read()==[[t[i].get(j,99) for j in range(m+1)] for i in range(m)]
            assert read()==[m]*m
            if b:
                start=g
                table=t
                scores=answers(t)
            else:
                assert answers(t)==scores
        for i in range(m):
            start[i].remove(m)
            table[i].pop(m)
            assert answers(distances(start))==scores and answers(table)==scores
            if i+1<m:
                assert distances(start)[i][m]==2
                assert m not in table[i] and m in table[i+1]
            scenarios+=1
        assert start==g
    assert not list(lines)
    ids=range(3)
    words=[w for n in range(2,8) for w in combinations_with_replacement(ids,n)]
    tally=[0]*4
    # Visible distances on four condensation chains, direct edges to all later levels.
    for levels in [(0,0,0),(0,0,1),(0,1,1),(0,1,2)]:
        dist=[[0 if i==j else 1 if levels[i]<=levels[j] else 99 for j in ids] for i in ids]
        profiles={}
        for ds in product((1,2,99),repeat=3):
            if any(ds[i]>dist[i][j]+ds[j] for i,j in product(ids,repeat=2)):
                continue
            t={i:{j:d for j,d in enumerate(dist[i]+[ds[i]]) if d<99} for i in ids}
            scores=tuple(best(t,w) for w in words)
            marks=frozenset((i,r[1],t[i][r[1]]) for w,r in zip(words,scores) if r for i in w)
            profiles[ds]=(scores,marks)
        for x,px in profiles.items():
            seen=set()
            for width in range(4):
                queue=[x]
                reached={x}
                for p in queue:
                    for y,py in profiles.items():
                        if y in reached or py[0]!=px[0]:
                            continue
                        if sum(i!=j for i,j in zip(p,y))<=width:
                            queue.append(y)
                            reached.add(y)
                for y in reached-seen:
                    if profiles[y]!=px:
                        continue
                    predicted=max([int(x!=y)]+[levels.count(levels[i]) for i in ids
                        if (x[i]==99)!=(y[i]==99)])
                    assert predicted==width
                    tally[width]+=1
                seen.update(reached)
            assert all(y in seen for y,py in profiles.items() if py==px)
    assert sum(tally)+scenarios<10000 and all(tally)
    print("widths 0 to 3",tally,"and",scenarios,"single-edge and table changes, duplicate IDs checked")
    t={a:{a:0,root:1},c:{c:0,a:1,root:2}}
    assert observe(t,[a,c])==([c],a,None)
    print("native parent and maximal absence passed")


if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="width-") as folder:
        run(Path(folder))
