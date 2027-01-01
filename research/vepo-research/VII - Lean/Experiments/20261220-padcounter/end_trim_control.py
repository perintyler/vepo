"""Compare literal vectors to the Lean trim counts."""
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
        compile_unit("EndCancel")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()





from itertools import combinations
from functools import lru_cache



def inspect(ms,A,B,d):
    patterns={}
    for bits in product(range(2),repeat=A+len(ms)+B):
        word=tuple(c for s,b in zip((0,)*A+ms+(0,)*B,bits) for c in ((0,b) if s else ((0,) if b else (0,0))))
        if len(word)==2*(A+B+len(ms))-d:
            patterns.setdefault(word,set()).add((sum(bits[:A]),sum(bits[-B:])))
    return patterns

def statistics(P,A,B):
    both=extra=corner=0
    for pairs in P.values():
        if any(i<A and j<B for i,j in pairs):continue
        if pairs=={(A,B)}:
            corner+=1
        elif any(i<A for i,j in pairs) and any(j<B for i,j in pairs):
            if (0,B) in pairs and (A,0) in pairs:
                both+=1
            else:
                extra+=1
    return both,extra,corner


def run(where,build=True):
    src="""import EndCancel
open EndTrim
#eval do
  for n in List.range 5 do
    for m in List.range (2^n) do
      let ms := (List.range n).map fun i => Nat.testBit m i
      for a in [1,2] do
        for b in [1,2] do
          for d in List.range (a+b+n+2) do
            IO.println [amount ms a b d, signed ms (a-1) (b-1) d]
"""
    got=iter(execute(src,where,build))
    cases=diff=pal=negative=0
    for n in range(5):
        for mask in range(2**n):
            ms=tuple(mask>>i&1 for i in range(n))
            for a,b in product(range(1,3),repeat=2):
                for d in range(a+b+n+2):
                    p=inspect(ms,a,b,d)
                    both,extra,corner=statistics(p,a,b)
                    signed=both+extra-corner
                    assert json.loads(next(got))==[len(p),signed]
                    cases+=1
                    negative+=signed<0
                    if d<=min(a,b):
                        assert signed==both
                    single=[sum(any(pair[k]<cap for pair in choices) for choices in p.values())
                            for k,cap in enumerate((a,b))]
                    if a==b and ms==ms[::-1]:
                        assert single[0]==single[1]
                        pal+=1
                    diff+=single[0]!=single[1]
    assert next(got,None) is None and negative and diff
    assert statistics(inspect((1,0,1),1,2,3),1,2)==(0,1,1)
    print(cases,"counts,",pal,"symmetric tests,",diff,"unequal,",negative,"negative")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="trim-vectors-") as folder:
        run(Path(folder))
