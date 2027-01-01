"""Check simultaneous explanations by enumerating all short and long choices."""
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
        compile_unit("WindowMass")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()





from itertools import combinations
from functools import lru_cache




def run(where,build=True):
    src="""import WindowMass
open EndTrim EndTrim.Layers EndTrim.Layers.Graph EndTrim.Layers.Window
def middle (p k : Nat) := (List.range p).map (Nat.testBit k)
def digitsOf (w : Word) := w.map Bool.toNat
#eval do
  for p in List.range 5 do
    for k in List.range (2^p) do
      for q in List.range 3 do
        for xs in [[],[0],[q],[q/2],[q/2,q/2]] do
          IO.println ((cube (shared (middle p k) q xs)).map digitsOf)
"""
    got=iter(execute(src,where,build))
    cases=paths=multi=0
    for p in range(5):
        for k,q in product(range(2**p),range(3)):
            ms=[0]*(2*q)+[(k>>i)&1 for i in range(p)]+[0]*(2*q)
            seen=[set() for _ in range(q+1)]
            for bits in product([0,1],repeat=len(ms)):
                paths+=1
                ts=['00' if b==0 else '01' if x else '0' for x,b in zip(ms,bits)]
                w=''.join(ts)
                if len(w)!=2*len(ms)-2*q:
                    continue
                l=ts[:2*q].count('0')
                r=ts[2*q+p:].count('0')
                if l+r==2*q and l%2==0:
                    multi+=w in seen[l//2]
                    seen[l//2].add(w)
            for xs in [[],[0],[q],[q//2],[q//2]*2]:
                expected=set.intersection(*(seen[i] for i in [0,*xs,q]))
                gotset=[''.join(map(str,w)) for w in json.loads(next(got))]
                assert sorted(gotset)==sorted(expected)
                cases+=1
    assert multi>0
    print(cases,"intersections,",paths,"paths,",multi,"repeated derivations")
    assert next(got,None) is None

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="window-1-") as folder:
        run(Path(folder))
