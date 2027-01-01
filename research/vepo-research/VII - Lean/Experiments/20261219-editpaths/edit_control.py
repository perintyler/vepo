"""BFS over equivalent small tables plus native and tie edit controls."""
from itertools import product
from pathlib import Path
import os
from collections import defaultdict,deque
import json
import re
import subprocess
import tempfile
import history_control as hist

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
        compile_unit("EditPlan")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def run(where,build=True):
    with tempfile.TemporaryDirectory(prefix="edit-history-") as folder:
        root,a,c=hist.extracted(Path(folder))
    excerpt=hist.program(root,a,c)
    tables=[tuple((n//3**i)%3 for i in range(4)) for n in range(81)]
    def signature(values):
        data={x:{j:values[2*x+j]-1 for j in range(2) if values[2*x+j]} for x in (0,1)}
        return tuple(hist.best(data,w) for w in [[0,0],[1,1],[0,1],[0,0,1],[0,1,1]])
    classes=defaultdict(list)
    for i,t in enumerate(tables):
        classes[signature(t)].append(i)
    def distance(i,j):
        return sum(a!=b for a,b in zip(tables[i],tables[j]))
    trials=[]
    for i,t in enumerate(tables):
        group=classes[signature(t)]
        found={i:0}
        todo=deque([i])
        while todo:
            a0=todo.popleft()
            for b0 in group:
                if b0 not in found and distance(a0,b0)==1:
                    found[b0]=found[a0]+1
                    todo.append(b0)
        for j in sorted(set(group)|{(i+1)%81}):
            trials.append([i,j,found.get(j,-1)])
    src="""
import EditPlan
open Envelope Envelope.Winners Envelope.Edits
def pack (ids ts : Word) (a b : Table) : Word :=
  match plan Guarded.localQuery ids ts a b with
  | none => [0]
  | some ds => 1 :: ds.map (fun c => 10*c.1+c.2)
""" + excerpt[excerpt.index("def table"):excerpt.index("def examine")]+"""
def casesToTest : List (List Nat) := """ + str([p[:2] for p in trials])+"""
#eval do
  for pair in casesToTest do
    IO.println (pack [2,3] [0,1] (table pair[0]!) (table pair[1]!))
""" + excerpt[excerpt.index("def tie"):excerpt.index("def slide")]+"""
#eval Guarded.run Guarded.localQuery [3,4] [0,1,2] [0,1,2] (tie 3 3) (tie 2 4)
#eval pack [3,4] [0,1,2] (tie 3 3) (tie 2 4)
#eval pack [2,2] [0,1,1] (table 4) (table 7)
""" + excerpt[excerpt.index("def native"):excerpt.index("def compareNative")]+ f"""
def noBase : Table := fun x i => if i={root} then none else native 1 x i
#eval pack [{a},{c}] [0,1,2] (native 1) noBase
#eval pack [{a},{c}] [0,1,2] noBase (native 1)
#eval pack [{a},{c}] [0,1,2] (native 1) (native 2)
"""
    answers=iter(execute(src,where,build))
    good=bad=0
    for i,j,d in trials:
        t,u=tables[i],tables[j]
        yes,*steps=json.loads(next(answers))
        assert yes==(d>=0)
        if yes:
            assert len(steps)==d==distance(i,j)
            v=list(t)
            for k in steps:
                x,y=divmod(k,10)
                assert x in (2,3) and y in (0,1)
                at=2*(x-2)+y
                assert v[at]!=u[at]
                v[at]=u[at]
                assert signature(v)==signature(t)
            assert tuple(v)==u
            good+=1
        else:
            bad+=1
    assert next(answers)=="true" and json.loads(next(answers))==[0]
    assert json.loads(next(answers))==[1,21]
    native=[json.loads(next(answers)) for _ in range(3)]
    for r in native[:2]:
        assert r[0]==1 and sorted(r[1:])==sorted([10*a+root,10*c+root])
    assert native[2]==[0] and not list(answers)
    print("classes",len(classes),"shortest paths",good,"rejected",bad)
    print("disconnected tie and duplicated grid passed, native",native)


if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="edit-check-") as folder:
        run(Path(folder))
