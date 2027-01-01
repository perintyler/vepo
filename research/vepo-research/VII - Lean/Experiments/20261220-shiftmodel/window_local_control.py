"""Exhaust centered layouts and test clipping, width and triple boundaries."""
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
        compile_unit("WindowFinal")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()





from itertools import combinations
from functools import lru_cache




def layouts():
    yield 2,1,{0}
    yield 9,2,{2,3,4,6}
    yield 18,2,{2,3,4,6}
    yield 16,4,{4,5,7}
    for q in range(1,6):
        for t in range(7):
            p=2*q+t
            for mask in range(1<<t):
                m={q+i for i in range(t) if mask>>i&1}
                ds=[v-u for u,v in combinations(sorted(m),2) if v-u<=q]
                if len({ds.count(d) for d in ds})<=1:
                    yield p,q,m

def run(where,build=True):
    src="""import WindowFinal
open EndTrim EndTrim.Layers EndTrim.Layers.Graph EndTrim.Layers.Window
def test (p q : Nat) (marks : List Nat) : IO Unit := do
  let ms := (List.range p).map fun i => !(marks.contains i)
  IO.println ((List.range (2^(q-1))).map fun b =>
    let xs := (shifts q).filter fun i => Nat.testBit b (i-1)
    (shared ms q xs).count true)
#eval do
"""+''.join(f"  test {p} {q} {sorted(m)}\n" for p,q,m in layouts())+"""
"""
    got=iter(execute(src,where,build))
    cases=wide=short=width=span=small=0
    for p,q,m in layouts():
        row=json.loads(next(got))
        inside=all(q<=x<p-q for x in m)
        ds=[v-u for u,v in combinations(sorted(m),2) if v-u<=q]
        counts={ds.count(d) for d in ds}
        assert len(counts)<=1
        k=next(iter(counts),1)
        triples=[c-a for a,b,c in combinations(sorted(m),3) if c-a<=q]
        info=[]
        for b,dim in enumerate(row):
            shifts=[0,*(i for i in range(1,q) if b>>(i-1)&1),q]
            e=sum(v-u in ds for u,v in combinations(shifts,2))
            x=p-q-len(shifts)*len(m)
            assert dim==sum(all(i+s not in m for s in shifts) for i in range(p-q))
            if inside:
                clash=any(sum(i+s in m for s in shifts)>=3 for i in range(p-q))
                assert (dim==x+k*e)==(not clash)
                assert (dim==max(0,x)+k*e)==(not clash and x>=0)
                short+=x<0 and not clash
                wide+=x>=0 and clash
                info.append((len(shifts)-2,dim==max(0,x)+k*e,(1<<dim)*(1<<(len(shifts)*len(m)))==1<<(p-q+k*e)))
        if not inside:
            assert (p,q,m,row)==(2,1,{0},[0])
            continue
        for n in range(q+1):
            room=(min(n+1,q-1)+2)*len(m)<=p-q
            good=(q not in triples) if n==0 else not triples
            actual=all(v for j,v,_ in info if j<=n+1)
            assert all(v for j,_,v in info if j<=n+1)==good
            assert actual==(room and good)
            cases+=1
            width+=good and not room
            span+=room and not good
            small+=n==0 and actual and bool(triples)
    assert min(width,span,small,short,wide)>0
    print(cases,"models,",width,"width only,",span,"triple only,",small,"short triples missed at zero")
    assert next(got,None) is None

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="window-5-") as folder:
        run(Path(folder))
