"""Check alternating alignments with an independent prefix recurrence."""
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
        compile_unit("BinaryRuns")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def lcs(u,v):
    last=[0]*(len(v)+1)
    for c in u:
        r=[0]
        for j,d in enumerate(v):
            r.append(max(r[j],last[j+1],last[j]+(c==d)))
        last=r
    return last[-1]


def run(where,build=True):
    src="""import BinaryRuns
open CutModel.Alignment CutModel.Alignment.Residual.Alternating
def runLists : Nat → List (List Nat)
  | 0 => [[]]
  | n+1 => (List.range 4).flatMap (fun k => (runLists n).map (List.cons k))
#eval do
  for m in List.range 5 do
    for ks in runLists m do
      for z in List.range 4 do
        IO.println (fast (source z ks) (target m))
"""
    want=[]
    for m in range(5):
        for ks in product(range(4),repeat=m):
            for z in range(4):
                w=''.join('a'*k+'b' for k in ks)+'a'*z
                d=lcs(w,'ab'*m)
                assert d==m+sum(k>0 for k in ks)
                want.append(d)
    assert list(map(int,execute(src,where,build)))==want
    print(len(want),"alignment checks, empty and surplus runs included")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="binary-run-") as folder:
        run(Path(folder))
