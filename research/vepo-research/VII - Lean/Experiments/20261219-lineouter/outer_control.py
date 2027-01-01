"""Check the length envelope using constructed witnesses and independent LCS scores."""
from pathlib import Path
from itertools import product
import os
import re
import tempfile
import subprocess
from extreme_control import dist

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
        compile_unit("RecordTable")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def cap(l,a,p,w,b,q,r):
    return min(a+p,b+q,max(min(b+r,p+l),min(q+r,a+l)))

def example(l,a,p,w,b,q,r,k):
    if k>min(b+r,p+l):
        t,L,P,A,W,Q,B,R=example(l,p,a,w,q,b,r,k)
        return (t,L,A,P,W,B,Q,R)
    u=max(0,k-p)
    v=max(0,k-b)
    pad=lambda x,n:x+"Z"*(n-len(x))
    return ("X"*(2*k)+"Y"*(2*k),pad("Y"*u,l),pad("X"*u,a),pad("Y"*(k-u),p),
            "Z"*w,pad("X"*(k-v),b),pad("Y"*v,q),pad("X"*v,r))

def price(t,l,a,p,w,b,q,r):
    def f(x,y):return dist(t,l+x+w+y+r)
    return f(a,b)+f(p,q)-f(a,q)-f(p,b)

def run(where,build=True):
    total=0
    for lengths in product(range(3),range(3),range(3),range(2),range(3),range(3),range(3)):
        for k in range(cap(*lengths)+1):
            v=example(*lengths,k)
            assert tuple(map(len,v[1:]))==lengths
            assert price(*v)==-2*k
            t,l,a,p,w,b,q,r=v
            assert price(t,l,a,p,w,q,b,r)==2*k
            total+=1
    print(total,"constructions checked both ways")
    cases=[("XY","","","X","","","Y","X"),("XXYY","","Z","XXX","G","Z","YYY","XX"),
           ("XXXYYY","","A","XXX","G","B","YYY","XXX")]
    for i in [0,1,2,3]:
        for r in [0,1,2,3]:
            args=(i,1,3,1,1,3,r)
            cases.append(example(*args,cap(*args)))
    def show(s):
        codes=dict(zip("XYZGAB",["some 0","some 1","none","some 4","some 2","some 3"]))
        return "["+",".join(map(codes.get,s))+"]"
    src="import RecordTable\nopen CutModel.Alignment\n"
    for case in cases:
        src+="#eval rapid "+" ".join(map(show,case))+"\n"
    ds=list(map(int,execute(src,where,build)))
    assert ds==[price(*case) for case in cases]
    assert ds[:3]==[-2,-4,-6]
    print("suffix counterexamples",ds[:3])
    print("minima varying prefix and suffix",ds[3:])

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="lf-outer-") as folder:
        run(Path(folder))
