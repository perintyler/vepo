"""Test the finest additive partition against projection sums and LF marker readback."""
from itertools import product
from pathlib import Path
import os
import re
import subprocess
import tempfile

import json
from suffix_row_control import word, row, score

from suffix_site_control import examples, source, masks, render

from suffix_corner_control import costs, range_of
import fixture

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
        compile_unit("SuffixComponents")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()





def native():
    with tempfile.TemporaryDirectory(prefix="lf-masks-") as tmp:
        root=Path(tmp)
        fixture.fixture(root)
        env={k:v for k,v in os.environ.items() if not k.startswith(("GIT_","VEPO_"))}
        def call(*args,data=None):
            return subprocess.check_output(["vepo",*args],input=data,text=True,
                                           cwd=root,env=env,timeout=30)
        def read(ref):
            return json.loads(call("read",ref,"marker","--json"))
        base=read("base")["delta_id"]
        observations={}
        for x in product(range(2),repeat=3):
            ref="mask"+"".join(map(str,x))
            word="".join(f"{i}\n" for i in x)
            call("fork",base,ref)
            call("edit",ref,"marker","--expected-delta-id",base,"--stdin","-m",ref,data=word)
            r=read(ref)
            assert read(r["delta_id"])==r and r["content"]==word
            observations[x]="".join(r["content"].splitlines())
        assert observations=={x:render([(i,"0","1") for i in range(3)],x) for x in observations}
        return {x:4-2*score(w,'0') for x,w in observations.items()}


def factor(c,k):
    base=c[(0,)*len(k)]
    for x,y in c.items():
        if y!=base+sum(c[tuple(a if b==z else 0 for a,b in zip(x,k))]-base for z in set(k)):
            return False
    return True


def run(where,build=True):
    src="""import SuffixComponents
open CutModel.Records CutModel.Alignment.Residual
def casesList : List (Word × List Site) := SAMPLES
#eval do
  for (t,ss) in casesList do
    IO.println (((ss.map Site.i).eraseDups.mergeSort).map (groups t ss))
  let ss : List Site := (List.range 3).map (fun i => ⟨i,[some 0],[some 1]⟩)
  IO.println ((List.range 3).map (groups [some 0] ss))
  IO.println (interactions [some 0] ss 0 1)
""".replace('SAMPLES',source())
    answers=list(map(json.loads,execute(src,where,build)))
    count=0
    for (t,ss),g in zip(examples(),answers[:-2],strict=True):
        c=costs(t,ss)
        n=len(g)
        assert n==len(next(iter(c))) and factor(c,g)
        for k in product(range(n),repeat=n):
            count+=1
            assert factor(c,k)==all(g[i]!=g[j] or k[i]==k[j] for i in range(n) for j in range(n))
    c=native()
    assert len(set(answers[-2]))==1 and set(answers[-1])==range_of(c,0,1)=={0,2}
    print(count,"taggings, eight marker masks in a disposable Vepo repository, one component")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="partition-tests-") as folder:
        run(Path(folder))
