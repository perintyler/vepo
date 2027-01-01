"""Check binary menus literally and compare marginal separation at late horizons."""
from marginal_control import product,Counter,gain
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
        compile_unit("RareMenuLaw")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def worlds(m):
    common=[j+4 for j in range(m) for _ in range(2)]
    return common+[0,0,1,1,2,2,3,3,3,3],common+[0,1,1,1,2,2,2,3,3,3]

def menu(xs,width):
    t=len(xs)
    ws=["0"*(t-i+x)+"1"+"0"*(i+1+width-x) for i,x in enumerate(xs)]
    assert all(len(w)==t+width+2 for w in ws)
    want=t+(t+width+1)
    out=[]
    for choices in product(*[(w,"0") for w in ws]):
        y="".join(choices)
        if len(y)==want:
            out.append(y)
    assert out==["0"*(t+x)+"1"+"0"*(t+width-x) for x in xs]
    return out

def run(where,build=True):
    for m in range(33):
        a,b=worlds(m)
        ca,cb=Counter(a),Counter(b)
        assert ca.keys()==cb.keys() and max(ca.values())==4 and max(cb.values())==3
        assert sum(x*x for x in ca.values())==sum(x*x for x in cb.values())
        assert len(a)==len(b)==2*m+10
        t=len(a)
        late=(t-1)*(2*t-1).bit_length()
        assert 5*gain(a,late)<3*gain(b,late)
        assert gain(a,1)==gain(b,1)
        if m<=3:
            u,v=menu(a,m+4),menu(b,m+4)
            assert u[:2*m]==v[:2*m] and gain(u,late)==gain(a,late) and gain(v,late)==gain(b,late)
    src="""import RareMenuLaw
open Occupancy.Marginal Occupancy.Marginal.Rare
#eval do
  for xs in [encoded 0 left,encoded 0 right] do
    IO.println ((report xs).map fun (z : Record (List Bool)) => z.2.2)
"""
    assert [json.loads(s) for s in execute(src,where,build)]==[[xs.count(x) for x in xs] for xs in worlds(0)]
    print("late pairs",33,"literal menus",8,"Lean records",20)

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="rare-") as folder:
        run(Path(folder))
