"""Check pooled observations by independent rows and shortest fresh paths."""
from pathlib import Path
import os
import re
import json
import tempfile
import subprocess
import history_control as hist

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
        compile_unit("PoolOptimum")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def rows(m,deep,alt):
    N=m+3
    graph={}
    for x in range(N):
        z=x in (0,m+2)
        row={x:0,x+N:1}
        if deep:
            row[x+2*N]=2
        for j in range(1,m+3):
            if j<=m and not (z or x==j):
                continue
            right=j in (m+2,alt)
            cost=2 if j==alt and deep else 1+(z==right)*(1+deep)
            row[3*N+j]=cost
        graph[x]=row
    return graph


def child(t,f,parents):
    row={f:0}
    for x in parents:
        for j,k in t[x].items():
            row[j]=min(k+1,row.get(j,k+1))
    return dict(t)|{f:row}


def run(where,build=True):
    with tempfile.TemporaryDirectory(prefix="pool-history-") as folder:
        root,a,c=hist.extracted(Path(folder))
    src="""
import PoolOptimum
open Envelope Envelope.Pool Envelope.QueryDAG
#eval do
  for m in List.range' 1 5 do
    IO.println (trial m).2
    IO.println ((trial m).1.parents (top m))
    for a in List.range (m+1) do
      IO.println (sink m (winner m a))
"""
    answers=iter(execute(src,where,build))
    total=0
    probes=0
    for m in range(1,6):
        f=4*(m+3)
        w=json.loads(next(answers))
        ys=json.loads(next(answers))
        expected=[int(next(answers)) for _ in range(m+1)]
        assert w==[0,f,f] and ys==list(range(1,m+1))
        for deep in [False,True]:
            base=[rows(m,deep,i) for i in range(m+1)]
            for mask in range(2**m):
                parents=[i for i in ys if mask>>(i-1)&1]
                graphs=[child(t,f,parents) for t in base]
                for query in (w,[0,0,f],[0,f],[f,f],[m+2,f,0],[0,f,f,f]):
                    rs=[hist.best(t,query) for t in graphs]
                    assert len({r and r[0] for r in rs})==1
                    moved=[i for i,r in enumerate(rs) if r!=rs[0]]
                    if deep:
                        assert not moved or moved==[rs[0][1]-3*(m+3)]
                    if query==w:
                        if not parents:
                            assert all(r is None for r in rs)
                        elif deep:
                            assert not moved
                        else:
                            assert moved==parents
                            if parents==ys:
                                assert rs==[(6,j) for j in expected]
                    total+=len(rs)
                    probes+=1
    assert not list(answers) and total<=10000
    print(probes,"questions",total,"winner comparisons, all masks through m=5")
    t={a:{a:0,root:1},c:{c:0,a:1,root:2}}
    assert hist.best(child(t,3,[a,c]),[a,3,3])==(2,a)
    assert hist.best(child(t,3,[]),[a,3,3]) is None
    print("native ranks and parents, synthetic child and disjoint control passed")


if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="pool-check-") as folder:
        run(Path(folder))
