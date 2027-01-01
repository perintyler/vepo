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
        compile_unit("RelativePrice")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def run(where,build=True):
    with tempfile.TemporaryDirectory(prefix="batch-history-") as folder:
        root,a,c=extracted(Path(folder))
    src="""
import RelativePrice
open Envelope Envelope.FixedLoss
#eval do
  for m in List.range 5 do
    for i in List.range' 1 m do
      for j in List.range' i (m-i+1) do
        let q := Target.test m i j
        IO.println q.2
        IO.println (q.1.parents (Pool.top m))
    for n in List.range (m+1) do
      for h in List.range (n+1) do
        IO.println (Conflicts.width (n-h) h)
        for p in List.range ((n-h)/2+1) do
          IO.println (Conflicts.Matching.price n h p)
"""
    lines=iter(execute(src,where,build))
    cases=cells=invalid=0
    for m in range(5):
        states=range(1,m+1)
        tests={}
        for i in states:
            for j in range(i,m+1):
                word,parents=[json.loads(next(lines)) for _ in range(2)]
                tests[i,j]={a:observe(child(rows(m,True,a),4*(m+3),parents),word)[1:] for a in states}
        price={}
        for n in range(m+1):
            for h in range(n+1):
                next(lines)
                for p in range((n-h)//2+1):
                    price[n,h,p]=int(next(lines))
        subsets=[frozenset(c) for t in range(m+1) for c in combinations(states,t)]
        plans=[]
        for size in range(4):
            for suite in combinations_with_replacement(tests,size):
                replies={i:tuple(repr(tests[q][i]) for q in suite) for i in states}
                for loss in range(3):
                    possible=set()
                    for d in range(min(loss,size)+1):
                        for erased in combinations(range(size),d):
                            groups={}
                            for i,row in replies.items():
                                sig=tuple(x for j,x in enumerate(row) if j not in erased)
                                groups.setdefault(sig,set()).add(i)
                            possible.update(frozenset(g) for g in groups.values())
                    for S in subsets:
                        variations=sum(len({testsig[j] for i,testsig in replies.items() if i in S})>1
                                       for j in range(size))
                        assert (variations<=loss)==(not S or any(S<=c for c in possible))
                    cells+=1
                    if loss==1:
                        plans.append((size,possible))
        for masks in combinations_with_replacement(range(8),m):
            def common(S):
                value=7
                for i in S:
                    value &= masks[i-1]
                return value
            cases+=1
            actual=next((size for size,possible in plans if all(common(c) for c in possible)),None)
            if not all(masks):
                assert actual is None
                invalid+=1
                continue
            best=m+3
            for U in subsets:
                if not common(U):
                    continue
                H={i for i in states if not common(U|{i})}
                pending=set(states)-U-H
                def match(V):
                    if not V:
                        return 0
                    a=min(V)
                    V=V-{a}
                    return max([match(V)]+[1+match(V-{b}) for b in V if common(U|{a,b})])
                best=min(best,price[m-len(U),len(H),match(pending)])
            assert actual==best,(masks,best,actual)
            if masks==(3,5,6):
                assert actual==2 and all(common(s) for s in subsets if len(s)<=2)
    assert cases+cells<10000 and not list(lines)
    print(cases,"relational profiles",invalid,"infeasible",cells,"list and loss combinations")
    t={a:{a:0,root:1},c:{c:0,a:1,root:2}}
    replies=[observe(t,[a,c]),None,observe(t,[a,c])]
    assert replies[0]==replies[2]==([c],a,None) and replies[1] is None
    print("external failure distinct from absent maximal answer passed")


if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="fixed-check-") as folder:
        run(Path(folder))
