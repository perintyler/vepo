"""Recover distinct old words from actual decorated outputs."""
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
        compile_unit("TagUnique")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()





from itertools import combinations
from functools import lru_cache




from end_trim_control import inspect
from end_query_control import decorate

def run(where,build=True):
    src="""import TagUnique
open EndTrim EndTrim.Tags
#eval do
  for n in List.range 3 do
    for i in List.range (2^n) do
      let ms := (List.range n).map fun j => Nat.testBit i j
      for d in [4,5] do
        for w in texts (query ms d 1 1 1) d do
          IO.println ((old ((w.drop 8).take (w.length-12))).map fun b => Bool.toNat b)
        IO.println "end"
"""
    got=iter(execute(src,where,build))
    cases=expanded=0
    for n in range(3):
        for i in range(2**n):
            ms=tuple(i>>j&1 for j in range(n))
            for d in [4,5]:
                old=inspect(ms,d,d,d)
                # Independent literal parser for all choices of this short query.
                words=set()
                for w in product(*[((0,0),(0,1)) if s else ((0,0),(0,))
                                   for s in decorate(ms,d,1,1,1)]):
                    if sum(len(x)==1 for x in w)==d:
                        words.add(sum(w,()))
                actual=[]
                while (s:=next(got))!="end":
                    actual.append(tuple(json.loads(s)))
                ref=[(0,)*4+w[8:-4]+(0,)*2 for w in words]
                assert sorted(actual)==sorted(ref) and set(ref)==set(old)
                cases+=len(words)
                expanded+=len(words)>len(old)
    assert next(got,None) is None and expanded
    # At d=2 a middle B can put a one in the fourth position of the old word.
    assert (0,0,0,1,0,0,0,0) in inspect((1,),2,2,2)
    assert all(not w[3] for w in inspect((1,),3,3,3))
    print(cases,"words recovered,",expanded,"cases with multiple extensions")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="tag-cuts-") as folder:
        run(Path(folder))
