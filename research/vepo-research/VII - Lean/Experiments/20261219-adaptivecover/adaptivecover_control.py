"""Solve common adaptive tree games by independent graph reply recursion."""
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
        compile_unit("CoverObstruction")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def run(where,build=True):
    with tempfile.TemporaryDirectory(prefix="batch-history-") as folder:
        root,a,c=extracted(Path(folder))
    src="""
import CoverObstruction
open Envelope Envelope.FixedLoss
#eval do
  for m in List.range 6 do
    for i in List.range' 1 m do
      for j in List.range' i (m-i+1) do
        let q := Target.test m i j
        IO.println q.2
        IO.println (q.1.parents (Pool.top m))

"""
    lines=iter(execute(src,where,build))
    from functools import cache
    games=0
    for m in range(6):
        states=range(1,m+1)
        tests={}
        for i in states:
            for j in range(i,m+1):
                word,parents=[json.loads(next(lines)) for _ in range(2)]
                tests[i,j]={a:observe(child(rows(m,True,a),4*(m+3),parents),word)[1:] for a in states}
        edges=list(combinations(states,2))
        masks=[frozenset(s) for k in range(m+1) for s in combinations(states,k)]
        for bits in range(1<<len(edges)):
            E=[set(z) for u,z in enumerate(edges) if bits>>u&1]
            cover=next(len(c) for c in masks if all(z&c for z in E))
            @cache
            def search(U,e):
                if all(not z<=U for z in E):
                    return 0
                costs=[]
                for result in tests.values():
                    parts={}
                    for i in U:
                        parts.setdefault(repr(result[i]),set()).add(i)
                    if len(parts)<2:
                        continue
                    pay=max(search(frozenset(t),e) for t in parts.values())
                    if e:
                        pay=max(pay,search(U,e-1))
                    costs.append(pay+1)
                return min(costs)
            for e in range(3):
                assert search(frozenset(states),e)==((cover+1)//2+e if cover else 0)
                games+=1
    assert games==3300 and not list(lines)
    allowed=[{2,3},{1,3},{1,2}]
    assert all(a&b for a,b in combinations(allowed,2)) and not set.intersection(*allowed)
    print(games,"adaptive games, pairwise relational obstruction passed")
    t={a:{a:0,root:1},c:{c:0,a:1,root:2}}
    replies=[observe(t,[a,c]),None,observe(t,[a,c])]
    assert replies[0]==replies[2]==([c],a,None) and replies[1] is None
    print("external failure distinct from absent maximal answer passed")


if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="fixed-check-") as folder:
        run(Path(folder))
