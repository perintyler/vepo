"""Check all small binary shapes by recursive reconstruction."""
from itertools import product
from pathlib import Path
import os
import re
import json
import subprocess
import tempfile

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
        compile_unit("LeafPrescribe")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()





from itertools import combinations
from functools import lru_cache



from leaf_route_control import PRE,shared,again,chain,sparse,term,path,leaves,depth,joint,restrictions,optima,least,ready


def shapes(d):
    if d==0:
        return [None]
    prev=shapes(d-1)
    return [None]+[(0,l,r) for l in prev for r in prev]


def paint(p,k,n):
    if p is None:
        return p
    _,l,r=p
    a,b=min(max(0,n-1),leaves(l)-1),min(max(0,n-1),leaves(r)-1)
    return k,paint(l,k+1,a),paint(r,k+n-b,b)


def preorder(p):
    return [] if p is None else [p[0]]+preorder(p[1])+preorder(p[2])


def fresh(p,seen=()):
    return p is None or (p[0] not in seen and all(fresh(q,seen+(p[0],)) for q in p[1:]))


def run(where,build=True):
    ps=shapes(3)
    src="import LeafPrescribe"+PRE+"""
def ps : List Plan := INPUT
#eval do
  for p in ps do
    for n in List.range (leaves p) do
      if depth p ≤ n then IO.println (queries (paint p 7 n))
""".replace("INPUT","["+",".join(map(term,ps))+"]")
    got=iter(execute(src,where,build))
    count=0
    for p in ps:
        for n in range(depth(p),leaves(p)):
            q=paint(p,7,n)
            assert fresh(q) and set(preorder(q))==set(range(7,7+n))
            assert json.loads(next(got))==preorder(q)
            count+=1
    assert next(got,None) is None
    q=paint(chain,0,1)
    assert not fresh(q) or len(set(preorder(q)))!=1
    assert len(set(preorder(paint(shared,0,4))))<4
    print(len(ps),"shapes,",count,"labelings, both bound violations checked")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="leaf-paint-") as folder:
        run(Path(folder))
