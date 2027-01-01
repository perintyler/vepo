"""Check both query translations using ordered comparisons computed from distances."""
from pathlib import Path
from itertools import product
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
        compile_unit("PairEquivalent")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def run(where,build=True):
    with tempfile.TemporaryDirectory(prefix="oracle-history-") as folder:
        root,a,c=extracted(Path(folder))
    src="""
import PairEquivalent
open Envelope Envelope.PairOracle
#eval do
  for m in List.range 6 do
    for i in List.range (m+2) do
      for j in List.range (m+2) do
        if m>0 then
          let q := Target.test m (clip m i) (clip m j)
          IO.println q.2
          IO.println (q.1.parents (Pool.top m))
        for a in List.range (m+1) do
          let v := oracle m a (i,j)
          IO.println [v.1,v.2]
"""
    lines=iter(execute(src,where,build))
    n=0
    for m in range(6):
        N=m+3
        ts=[rows(m,True,i) for i in range(m+1)]
        for i,j in product(range(m+2),repeat=2):
            word,parents=([json.loads(next(lines)) for _ in range(2)] if m else ([],[]))
            answers=[]
            for alt,t in enumerate(ts):
                out=observe(child(t,4*N,parents),word)
                answers.append(out)
                if m:
                    x,y=parents
                    got=y if out[1]!=3*N+y else x if out[2]!=3*N+x else 0
                else:
                    got=0
                assert json.loads(next(lines))==[0<k<=m and k==got for k in (i,j)]
                n+=1
            assert len({tuple(v[0]) for v in answers})==1
            for v in (1,2):
                tag=(answers[0][v] or 0)-3*N
                for alt,r in enumerate(answers):
                    assert r[v]==answers[tag if tag==alt else 0][v]
        for mask in range(2**m):
            parents=[i for i in range(1,m+1) if mask>>(i-1)&1]
            f=4*N
            for word in ([0,f,f],[0,m+2,f],[0,f,0],[f],[0,m+2,f,0]):
                answers=[observe(child(t,f,parents),word) for t in ts]
                n+=len(answers)
                changed={i for i,r in enumerate(answers) if r!=answers[0]}
                tags={(v or 0)-3*N for v in answers[0][1:]}
                assert changed<=tags and len(changed)<=2
    assert not list(lines) and n<=10000
    print(n,"single-world replies including illegal indices, duplicate pairs and empty words")
    t={a:{a:0,root:1},c:{c:0,a:1,root:2}}
    assert observe(t,[a,c,c])==([c],a,None)
    assert observe(t,[])==([],None,None)
    print("ordered native and empty controls passed")


if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="oracle-check-") as folder:
        run(Path(folder))
