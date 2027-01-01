"""Recheck small tables and native controls with the feasibility-query tree."""
from pathlib import Path
from itertools import product
import json
import os
import re
import subprocess
import tempfile
import history_control as hist
import elimination_control as reuse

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
        compile_unit("QueryBudget")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def decision(root,a,c):
    src=hist.program(root,a,c)
    src=src[src.index("def table"):].replace("report (Data.run ","result (Guarded.Job.decision ")
    return """
import QueryBudget
open Envelope Envelope.Winners
def result (j : Guarded.Job Bool) : Word :=
  [if Guarded.Job.eval Guarded.localQuery j then 1 else 0,
    Guarded.Job.calls Guarded.localQuery j]
""" + src.replace("#eval let e := slide 4 4; e.take 3 ++ [(e.drop 3).count 3,(e.drop 3).count 4]","#eval slide 4 4")+"""
def force : Guarded.Rules :=
  [Guarded.mandatory (includeID 0),
   ⟨(· == 2),⟨fun i => if i=1 then -1 else 0,0⟩⟩,
   ⟨(· == 3),⟨fun i => if i=2 then -1 else 0,0⟩⟩]
#eval Guarded.greatest Guarded.localQuery force [0,1,2,3]
#eval Guarded.greatest Guarded.localQuery force [0,1,2]
#eval Guarded.greatest Guarded.localQuery force [1,2]
#eval Guarded.greatest Guarded.localQuery force []
#eval result (Guarded.Job.decision [] [] [] (table 0) (table 0))
"""


def prefixes(matrix,x,b):
    src=reuse.program(matrix,x,b)
    tests=src[src.index("def bit"):src.index("#eval [possible")]
    tests+=src[src.index("def saved"):src.index("#eval (findSuffix")]
    return """import QueryBudget
open Envelope Envelope.Winners
""" + tests.replace("can (","Guarded.possible Guarded.localQuery (").replace(
        "agree ","Guarded.reuse (Guarded.possible Guarded.localQuery) ").replace(
        "full f actual","Guarded.reusable Guarded.localQuery f actual")


def run(where,build=True):
    with tempfile.TemporaryDirectory(prefix="guarded-history-") as folder:
        root,a,c=hist.extracted(Path(folder))
    answers=iter(execute(decision(root,a,c),where,build))
    total=peak=0
    for x in (0,2):
        y=x+1
        samples=[[x,x],[y,y],[x,y],[x,x,y],[x,y,y]]
        cases=[]
        for n in range(81):
            t={i:{} for i in (x,y)}
            for i,j in product((x,y),range(2)):
                v=n//(3**((i%2)*2+j))%3
                if v:
                    t[i][j]=v-1
            cases.append(([hist.best(t,w) for w in samples],
                          [j in t[i] for i,j in product((x,y),repeat=2)]))
        for k,l in product(cases,repeat=2):
            bit,calls=json.loads(next(answers))
            assert bit==(k==l) and 0<=calls<=16
            total+=1
            peak=max(peak,calls)
    more=[json.loads(t) for t in answers]
    print("history comparisons",total,"maximum calls",peak)
    print("slides, native comparisons, supports, empty",more)
    assert [e[0] for e in more[:5]]==[1,0,1,0,0]
    assert more[5:]==[[0,1,2,3],[0],[],[],[1,0]]
    with tempfile.TemporaryDirectory(prefix="guarded-reuse-") as folder:
        matrix,x,b=reuse.native(Path(folder))
    checks,actual=execute(prefixes(matrix,x,b),where,False)
    assert checks=="".join("1" if t else "0" for t in reuse.expected())
    assert json.loads(actual)==[True,False]
    print("prefix decisions",len(checks),"native",matrix,actual)


if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="guarded-replay-") as folder:
        run(Path(folder))

