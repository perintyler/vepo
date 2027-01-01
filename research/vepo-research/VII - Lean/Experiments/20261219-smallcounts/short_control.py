"""Reuse the original small exhaustive and native checks with the new Lean entry point."""
from collections import Counter
from itertools import product
from pathlib import Path
import json
import os
import re
import subprocess
import tempfile
from history_control import extracted,program,check,best

def execute(source,where,build):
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
        compile_unit("BriefData")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[:1000],result.stderr)
    return [json.loads(line) for line in result.stdout.splitlines()]


def small_program(root,a,c):
    source=program(root,a,c).replace("import HistoryData","import BriefData")
    return source.replace("Data.run","Brief.run")+"""
open Counts
def hard (n : Nat) : System Nat :=
  List.replicate n ⟨fun i => if i=0 then 2 else 0,1⟩ ++
    [⟨fun i => if i=0 then -2 else 1,0⟩]
#eval ((Short.solve [0,1] (hard 12)).getD [])
#eval ((Short.solve [0,1] (hard 1)).getD [])
#eval ((solve [0,1] (hard 12)).getD [])
"""


def run(where,build=True):
    with tempfile.TemporaryDirectory(prefix="history-test-") as folder:
        root,a,c=extracted(Path(folder))
    answers=iter(execute(small_program(root,a,c),where,build))
    counts=Counter()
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
            key=([best(t,w) for w in samples],
                 [j in t[i] for i,j in product((x,y),repeat=2)])
            cases.append((t,key))
        for (t,k),(u,l) in product(cases,repeat=2):
            e=next(answers)
            assert (k==l)==(not e),(t,u,e,k,l)
            if e:
                check(t,u,e,y+1)
                if e[0]:
                    assert 2<=len(e)-3<=63 and e[2]<=len(e)-3
            counts[x,e[0] if e else "same"]+=1
    print("exhaustive",counts)
    assert next(answers)==[]
    def tie(v):
        return {3:{3:0,0:v,1:1,2:5},4:{4:0,0:v,1:5,2:1}}
    e=next(answers)
    assert e==[1,0,6,1,1]
    check(tie(3),tie(4),[1,0,6,3,4],5)
    print("sliding control direction, ID, cost, multiplicities",e)
    t={a:{a:0,root:1},c:{c:0,a:1,root:2}}
    assert next(answers)==[]
    more=next(answers)
    check(t,{a:t[a],c:{c:0,a:2,root:2}},more,3)
    less=next(answers)
    check(t,{a:{root:1},c:{c:0,root:2}},less,3)
    print("native shadow removed, charge altered, reach altered",[],more,less)
    many,one,old=list(answers)
    print('12 repeats, one, old method',many,one,old)
    assert one==many==[1,2] and sum(old)>sum(many)


if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="substitution-replay-") as folder:
        run(Path(folder),True)
