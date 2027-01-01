"""Check every simple conflict graph through five vertices by independent multiset enumeration."""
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
        compile_unit("ConflictPrice")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def run(where,build=True):
    with tempfile.TemporaryDirectory(prefix="batch-history-") as folder:
        root,a,c=extracted(Path(folder))
    src="""
import ConflictPrice
open Envelope Envelope.FixedLoss
#eval do
  for m in List.range 6 do
    for i in List.range' 1 m do
      for j in List.range' i (m-i+1) do
        let q := Target.test m i j
        IO.println q.2
        IO.println (q.1.parents (Pool.top m))
    IO.println (Guaranteed.cost m)
    for n in List.range (m+1) do
      for h in List.range (n+1) do
        IO.println (Conflicts.width (n-h) h)
        for p in List.range ((n-h)/2+1) do
          IO.println (Conflicts.Matching.price n h p)
"""
    lines=iter(execute(src,where,build))
    suites=graphs=rescued=strict=0
    for m in range(6):
        states=range(1,m+1)
        tests={}
        for i in states:
            for j in range(i,m+1):
                word,parents=[json.loads(next(lines)) for _ in range(2)]
                tests[i,j]={a:observe(child(rows(m,True,a),4*(m+3),parents),word)[1:] for a in states}
        total=int(next(lines))
        width={}
        price={}
        for n in range(m+1):
            for h in range(n+1):
                width[n,h]=int(next(lines))
                for p in range((n-h)//2+1):
                    price[n,h,p]=int(next(lines))
        edges=list(combinations(states,2))
        # Mask of pairs separated even after one whole answer is lost.
        minima={}
        for length in range(total+1):
            for suite in combinations_with_replacement(tests,length):
                suites+=1
                mask=sum(1<<u for u,(i,j) in enumerate(edges)
                         if sum(tests[q][i]!=tests[q][j] for q in suite)>=2)
                minima.setdefault(mask,length)
        for bits in range(1<<len(edges)):
            optimal=min(length for mask,length in minima.items() if mask&bits==bits)
            E={z for u,z in enumerate(edges) if bits>>u&1}
            def match(nodes):
                if not nodes:
                    return 0
                a,*others=nodes
                return max([match(others)]+[1+match([z for z in others if z!=b])
                           for b in others if (a,b) not in E])
            best=total+1
            for flags in product((0,1),repeat=m):
                S={i for i in states if flags[i-1]}
                if any(i not in S and j not in S for i,j in E):
                    continue
                H={i for i in S if any(tuple(sorted((i,j))) in E for j in set(states)-S)}
                n,h,p=len(S),len(H),match(sorted(S-H))
                raw=min(a+width[n-2*a,b] for a in range(p+1) for b in range(h,n-2*a+1))
                assert price[n,h,p]==raw,(E,S,H,p)
                if raw<min(p+width[n-2*p,b] for b in range(h,n-2*p+1)):
                    rescued+=1
                best=min(best,raw)
            assert best==optimal,(E,best,optimal)
            strict+=best<total and bool(E)
            graphs+=1
    assert suites+graphs<10000 and not list(lines) and rescued>0 and strict>0
    print(graphs,"graphs",suites,"multisets",rescued,"covers needing fewer than maximum pairs",strict,"strict improvements")
    t={a:{a:0,root:1},c:{c:0,a:1,root:2}}
    replies=[observe(t,[a,c]),None,observe(t,[a,c])]
    assert replies[0]==replies[2]==([c],a,None) and replies[1] is None
    print("external failure distinct from absent maximal answer passed")


if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="fixed-check-") as folder:
        run(Path(folder))
