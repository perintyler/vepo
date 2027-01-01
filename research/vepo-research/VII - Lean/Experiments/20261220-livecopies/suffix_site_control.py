"""Compare repeated site decisions to direct enumeration of consistent assignments."""
from itertools import product
from pathlib import Path
import os
import re
import subprocess
import tempfile

import json
from suffix_row_control import word, row, score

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
        compile_unit("SuffixRows")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()





def examples():
    cases=[[],[(0,'','0')]*2,[(0,'','0'),(1,'','0')],
           [(i,'0','') for i in range(3)],[(0,'0','1'),(1,'1','0'),(0,'10',''),(2,'','1')],
           [(0,'0','1'),(1,'1','0'),(2,'0','1'),(3,'11','00')],
           [(0,'','01'),(1,'10',''),(2,'','1'),(0,'1','0')]]
    return list(product(['','0','00','01','10','101'],cases))


def source():
    def site(z):
        i,a,b=z
        return f'⟨{i},{word(a)},{word(b)}⟩'
    return '['+', '.join('('+word(t)+',['+','.join(map(site,ss))+'])'
                         for t,ss in examples())+']'


def render(ss,x):
    return ''.join((a,b)[x[i]] for i,a,b in ss)


def masks(ss):
    return product(range(2), repeat=len(set(i for i,_,_ in ss)))


def run(where,build=True):
    src="""import SuffixRows
open CutModel.Records CutModel.Alignment.Residual
def casesList : List (Word × List Site) := SAMPLES
#eval do
  for (t,ss) in casesList do
    IO.println (rows t ss)
  IO.println ((rows [some 0,some 1] ((List.range 48).map (fun i => ⟨i,[some 0],[some 1]⟩))).length)
""".replace('SAMPLES',source())
    got=execute(src,where,build)
    count=0
    for (t,ss),line in zip(examples(),got[:-1],strict=True):
        expect={tuple(row(render(ss,x),t)) for x in masks(ss)}
        v=json.loads(line)
        assert set(map(tuple,v))==expect and len(v)==len(expect)
        count+=len(v)
    assert got[-1]=='3',got[-1]
    print(len(examples()),"families",count,"distinct rows plus 48 sites ending in 3 rows")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="site-tests-") as folder:
        run(Path(folder))
