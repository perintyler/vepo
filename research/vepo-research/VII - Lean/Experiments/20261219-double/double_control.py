"""Compare ordered joint requests against separately computed ranked distance sums."""
from pathlib import Path
import os
import re
import json
import tempfile
import subprocess
from history_control import best,extracted
from pool_control import child,rows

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
        compile_unit("DoubleOptimum")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def observe(g,w):
    xs=[x for x in dict.fromkeys(w) if not any(y!=x and x in g[y] for y in w)]
    def which(xs):
        z=best(g,xs) if len(xs)>=2 else None
        return z and z[1]
    return xs,which(w),which(xs)


def run(where,build=True):
    with tempfile.TemporaryDirectory(prefix="double-history-") as folder:
        root,a,c=extracted(Path(folder))
    src="""
import DoubleOptimum
open Envelope Envelope.QueryDAG Envelope.DoubleQuery
#eval do
  for m in List.range' 1 10 do
    IO.println (last m).2
    for j in List.range' 2 (m-1) do
      let q := DoubleQuery.trial m (j-1) j
      IO.println q.2
      IO.println (q.1.parents (Pool.top m))
      IO.println (three m)
"""
    lines=iter(execute(src,where,build))
    tests=0
    for m in range(1,11):
        n=m+3
        f=4*n
        w1=json.loads(next(lines))
        prep={}
        for j in range(2,m+1):
            w,parents,xs=[json.loads(next(lines)) for _ in range(3)]
            prep[j]=w,parents,xs
        for alt in range(m+1):
            t=rows(m,True,alt)
            result=[m+1]
            for j in range(m,1,-2):
                w,parents,xs=prep[j]
                g=child(t,f,parents)
                ys,b,d=observe(g,w)
                tests+=2
                assert ys==xs and (b==3*n+j)==(j!=alt) and (d==3*n+j-1)==(j-1!=alt)
                if b==3*n+j:
                    result.append(j)
                if d==3*n+j-1:
                    result.append(j-1)
                assert observe(g,xs)[1:]==(d,d)
                tests+=2
            if m%2:
                _,b,d=observe(t,w1)
                tests+=2
                assert b==d
                if b==3*n+1:
                    result.append(1)
            assert sorted(result)==[i for i in range(1,m+2) if i!=alt]
    assert not list(lines) and tests<=5000
    print(tests,"comparisons m=1..10 including odd tails and dominance controls")
    t={a:{a:0,root:1},c:{c:0,a:1,root:2}}
    assert observe(t,[a,c,a])==([c],a,None)
    assert observe(t,[c,c])==([c],c,None)
    print("native parent chain, singleton absence and duplicate controls passed")


if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="double-check-") as folder:
        run(Path(folder))
