"""Compare fixed-shift masks against actual menu choices."""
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
        compile_unit("WindowMask")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()





from itertools import combinations
from functools import lru_cache




def run(where,build=True):
    src="""import WindowMask
open EndTrim EndTrim.Layers EndTrim.Layers.Graph EndTrim.Layers.Window
def middle (p k : Nat) := (List.range p).map (Nat.testBit k)
def digitsOf (w : Word) := w.map Bool.toNat
#eval do
  for p in List.range 6 do
    for k in List.range (2^p) do
      for q in List.range 4 do
        for i in List.range (q+1) do
          IO.println ((cube (mask (middle p k) q i)).map digitsOf)
"""
    got=iter(execute(src,where,build))
    cases=rows=0
    for p in range(6):
        for k in range(2**p):
            ms=[(k>>j)&1 for j in range(p)]
            for q in range(4):
                for i in range(q+1):
                    expected=set()
                    for choices in product([0,1],repeat=p):
                        tokens=['00' if b==0 else '01' if t else '0'
                                for b,t in zip(choices,ms)]
                        s=''.join(tokens)
                        if len(s)==2*p:
                            expected.add('0'*(4*q-2*i)+s+'0'*(2*q+2*i))
                    found=[''.join(map(str,w)) for w in json.loads(next(got))]
                    assert sorted(found)==sorted(expected)
                    cases+=1
                    rows+=len(found)
    print(cases,"masks and",rows,"outputs, short internal sites excluded")
    assert next(got,None) is None

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="window-0-") as folder:
        run(Path(folder))
