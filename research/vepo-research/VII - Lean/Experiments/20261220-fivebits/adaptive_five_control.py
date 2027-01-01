"""Check the five-label witness and disposable LF readback at a single guarded revision."""
from itertools import product
from pathlib import Path
import os
import re
import json
import subprocess
import tempfile

from alternating_control import lcs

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
        compile_unit("AdaptiveExampleLaw")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




PRELUDE="""
open CutModel CutModel.Alignment CutModel.Alignment.Residual CutModel.Alignment.Residual.Alternating
def letters (cs : Formula) (ls : Clause) (x : Bits) :=
  (render (file cs ls) x).map (fun c => if c=a then 0 else 1)
def assignment (n : Nat) : Bits := fun i => n.testBit i
def inspectFile (cs : Formula) (ls : Clause) (x : Bits) : IO Unit := do
  let w := render (file cs ls) x
  let t := target cs.length
  IO.println (letters cs ls x)
  IO.println (w.length+t.length-2*fast w t)
"""

def dist(w,m):
    return len(w)+2*m-2*lcs(w,[0,1]*m)



import fixture
from itertools import product,combinations
from adaptive_spectrum_control import optima,ready

def price(x,coeff):
    a,b,c,d,e=[x>>i&1 for i in range(5)]
    return sum(q*t for q,t in zip(coeff,[
        (1-a)*b*c*(1-d),(1-a)*b*c*(1-e),(1-a)*b*d*(1-e),
        a*c*b*(1-d),a*c*b*(1-e),a*c*d*(1-e)
    ]))

def signed(x):
    a,b,c,d,e=[x>>i&1 for i in range(5)]
    return -(1-a)*b*(c*d+c*e+d*e)-2*a*c*(b*d+b*e+d*e)

def solve():
    print('signed',optima(list(map(signed,range(32)))))
    for coeff in sorted(product(range(3),repeat=6),key=sum):
        vals=[price(x,coeff) for x in range(32)]
        if optima(vals)==(2,3):
            print(coeff,vals)
            return coeff

def native(words):
    with tempfile.TemporaryDirectory(prefix="five-labels-") as tmp:
        root=Path(tmp)
        fixture.fixture(root)
        env={k:v for k,v in os.environ.items() if not k.startswith(("GIT_","VEPO_"))}
        def call(*args,data=None):
            return subprocess.check_output(["vepo",*args],input=data,text=True,
                                           cwd=root,env=env,timeout=30)
        def read(ref,path):
            return json.loads(call("read",ref,path,"--json"))
        base=read("base","marker")["delta_id"]
        call("fork",base,"costs")
        rows=[dict(path=p,content="".join(f"{i}\n" for i in w),expected_digest="<missing>")
              for p,w in words.items()]
        call("edit","costs","--expected-delta-id",base,"--batch","-","-m","costs",
             data=json.dumps(rows))
        saved=read("costs","target")["delta_id"]
        result={}
        for r in rows:
            p=r["path"]
            d=read(saved,p)
            assert d["delta_id"]==saved and d["path"]==p and d["content"]==r["content"]
            result[p]=list(map(int,d["content"].splitlines()))
        print("Disposable saved Delta",saved)
        return result


def run(where,build=True):
    src="import AdaptiveExampleLaw"+PRELUDE+"""
open CutModel.Alignment.Residual.PairwiseCost.Adaptive.SupportGap.Five
#eval do
  for i in List.range 32 do inspectFile cs [] (assignment i)
"""
    got=iter(execute(src,where,build))
    coeff=solve()
    assert coeff==(0,0,1,1,1,1)
    costs=[]
    words={"target":[0,1]*4}
    for i in range(32):
        w=json.loads(next(got))
        c=int(next(got))
        assert len(w)==20 and c==dist(w,4)==12+2*price(i,coeff)
        costs.append(c)
        words[f"case-{i}"]=w
    assert next(got,None) is None and optima(costs)==(2,3)
    readback=native(words)
    assert readback==words
    assert [28-2*lcs(readback[f"case-{i}"],readback["target"]) for i in range(32)]==costs
    print("32 assignments and LF readbacks, target 8, rendered 20, depth 2 fixed 3")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="five-tests-") as folder:
        run(Path(folder))
