"""Verify residual rows and finite prefix probes by independent subsequence enumeration."""
from itertools import product
from functools import lru_cache
from pathlib import Path
import os
import re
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
        compile_unit("SuffixOffset")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




@lru_cache(None)
def subs(w):
    return {''.join(x for x,b in zip(w,m) if b) for m in product(range(2), repeat=len(w))}


def score(w,t):
    return max(map(len,subs(w)&subs(t)))


def row(w,t):
    return [score(w,t[i:]) for i in range(len(t)+1)]


def word(w):
    return '['+', '.join('some '+c for c in w)+']'


def run(where,build=True):
    words=[''.join(w) for n in range(4) for w in product('01',repeat=n)]
    src="""import SuffixOffset
open CutModel.Records CutModel.Alignment
def sample : List Word := WORDS
#eval do
  for t in sample do
    for w in sample do
      IO.println (table t w)
      for i in List.range (t.length+1) do
        IO.println (fast (t.take i++w) t)
""".replace('WORDS','['+','.join(map(word,words))+']')
    expected=[]
    for t,w in product(words,repeat=2):
        r=row(w,t)
        expected.append(str(r))
        for i in range(len(t)+1):
            n=score(t[:i]+w,t)
            assert n==i+r[i]
            expected.append(str(n))
    assert execute(src,where,build)==expected
    print(len(words)**2,"suffix rows",len(expected)-len(words)**2,"exposing prefix probes")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="row-tests-") as folder:
        run(Path(folder))
