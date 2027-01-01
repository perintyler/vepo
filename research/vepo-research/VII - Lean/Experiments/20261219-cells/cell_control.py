"""Rebuild the fresh probe graph and check every small delay mask."""
from itertools import product
from pathlib import Path
import os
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
        compile_unit("CellMask")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def run(where,build=True):
    with tempfile.TemporaryDirectory(prefix="cells-history-") as folder:
        root,a,c=hist.extracted(Path(folder))
    excerpt=hist.program(root,a,c)
    src="""
import CellMask
open Envelope Envelope.Winners Envelope.Cells
def costs := [[2,1,3],[2,3,1],[5,1,1]]
def t : Table := fun x j => (costs[x-4]?.getD [])[j]?
def info (ids ts : Word) (f : Table) := do
  let q := Guarded.localQuery
  for i in ts do
    IO.println (activeInputs q f ids ts i)
    IO.println (ids.filter fun x => keep q f ids ts x i)
  let es := suite q f ids ts
  IO.println es.length
  for e in es do
    IO.println (1::e.label::e.limit::e.start::e.tail)
#eval info [4,5,6] [0,1,2] t
def dominated : Table := fun _ i => if i<2 then some (2*i) else none
#eval info [0,1] [0,1,2] dominated
""" + excerpt[excerpt.index("def native"):excerpt.index("def compareNative")]+ f"""
#eval info [{a},{c}] [0,1,2] (native 1)
"""
    answers=iter(execute(src,where,build))
    def examine(t,used):
        ids=list(t.keys())
        live=[]
        for i in range(3):
            assert json.loads(next(answers))==used[i]
            mask=[x for x in ids if x in used[i] or (i in ids and i in t[x])]
            assert json.loads(next(answers))==mask
            if used[i]:
                live.append(i)
        es=[json.loads(next(answers)) for _ in range(int(next(answers)))]
        assert [e[1] for e in es]==live
        for e in es:
            j=e[1]
            assert set(e[3:])==set(used[j])
            assert hist.best(t,e[3:])==(e[2],j) and hist.replay(t,e,10)==j
        print("probes",[(e[1],e[2],len(e)-3) for e in es])
        cells=[(x,i) for x in t for i in t[x]]
        def trial(mask,delete):
            u={x:dict(row) for x,row in t.items()}
            changed=set()
            for n,(x,i) in enumerate(cells):
                if mask>>n&1:
                    if x in used[i]:
                        changed.add(i)
                    if delete:
                        del u[x][i]
                    else:
                        u[x][i]+=1
            flips={e[1] for e in es if hist.replay(u,e,10)!=e[1]}
            assert flips==changed
            return not flips
        passed=sum(trial(m,b) for m in range(2**len(cells)) for b in [False,True])
        print("deletion and unit-delay masks",2**(len(cells)+1),"passing raw suite",passed)
        assert passed==2**(1+len(cells)-sum(map(len,used)))
    examine({4:{0:2,1:1,2:3},5:{0:2,1:3,2:1},6:{0:5,1:1,2:1}},
            [[4,5],[4,5,6],[4,5,6]])
    examine({0:{0:0,1:2},1:{0:0,1:2}},[[0,1],[],[]])
    native={a:{a:0,root:1},c:{a:1,c:0,root:2}}
    used=[[],[],[]]
    used[a]=[a,c]
    used[c]=[c]
    examine(native,used)
    assert not list(answers)


if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="cells-") as folder:
        run(Path(folder))
