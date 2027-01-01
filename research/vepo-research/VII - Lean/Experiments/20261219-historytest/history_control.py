"""Independent checks on the full finite-table diagnostic."""
from collections import Counter
from contextlib import closing
from itertools import product
from pathlib import Path
import json
import os
import re
import sqlite3
import subprocess
import tempfile

from fixture import fixture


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
        compile_unit("HistoryData")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[:1000],result.stderr)
    return [json.loads(line) for line in result.stdout.splitlines()]


def extracted(root):
    fixture(root)
    env={k:v for k,v in os.environ.items() if not k.startswith(("GIT_", "VEPO_"))}
    def resolve(ref):
        return json.loads(subprocess.check_output(
            ["vepo","read",ref,"marker","--json"],cwd=root,env=env))["delta_id"]
    base,a,c=map(resolve,["base","aa","cc"])
    names=sorted([base,a,c])
    with closing(sqlite3.connect((root/".vepo/vepo.db").as_uri()+"?mode=ro",uri=True)) as db:
        def parents(t):
            return [x for x, in db.execute(
                "select parent_id from delta_parents where delta_id=?", (t,))]
        assert [parents(t) for t in (c,a,base)]==[[a],[base],[]]
    print("native lexical order",names)
    return names.index(base),names.index(a),names.index(c)


def program(root,a,c):
    return """
import HistoryData
open Envelope Envelope.Winners Envelope.Duel
def report : Option Counter → List Nat
  | none => []
  | some (.reach x y) => [0,x,y]
  | some (.fromLeft e) => 1::e.label::e.limit::e.start::e.tail
  | some (.fromRight e) => 2::e.label::e.limit::e.start::e.tail
def table (n : Nat) : Table := fun x i =>
  match n / (3^((x%2)*2+i)) % 3 with
  | 0 => none
  | d => some (d-1)
def examine (x n m : Nat) :=
  report (Data.run [x,x+1] [0,1] [0,1] (table n) (table m))
#eval do
  for x in [0,2] do
    for n in List.range 81 do
      for m in List.range 81 do
        IO.println (examine x n m)
def tie (a b : Nat) : Table := fun x i =>
  if x=i then some 0
  else if i=0 then some (if x=3 then a else b)
  else if i=1 then some (if x=3 then 1 else 5)
  else if i=2 then some (if x=3 then 5 else 1)
  else none
def slide (a b : Nat) :=
  report (Data.run [3,4] (List.range 5) (List.range 5) (tie 3 3) (tie a b))
#eval slide 2 4
#eval let e := slide 4 4; e.take 3 ++ [(e.drop 3).count 3,(e.drop 3).count 4]
""" + f"""
def native (d : Nat) : Table := fun x i =>
  if x=i then some 0
  else if i={root} then some (if x={a} then 1 else 2)
  else if x={c} ∧ i={a} then some d
  else none
def compareNative (ts : Word) (d : Nat) :=
  report (Data.run [{a},{c}] (List.range 3) ts (native 1) (native d))
#eval IO.println <| compareNative [{a},{c}] 1
#eval IO.println <| compareNative (List.range 3) 2
#eval IO.println <| compareNative [{root},{c}] 1
"""


def best(t,w):
    common=set.intersection(*(set(t[x]) for x in w))
    return min(((sum(t[x][i] for x in w),i) for i in common),default=None)


def replay(t,e,B):
    if e[0]==0:
        _,x,y=e
        return [B] if y in t[x] else [B,y]
    _,i,s,a,*tail=e
    assert tail and i<B and a in t and set(tail)<=t.keys()
    graph=dict(t)
    def node(j,*parents):
        row={j:0}
        for p in parents:
            for k,v in graph[p].items():
                row[k]=min(row.get(k,v+1),v+1)
        graph[j]=row
    node(B)
    for j in range(B+1,B+s+1):
        node(j,j-1)
    node(B+s+1,a,B+s)
    for x in t:
        node(B+s+2+x,x,B)
    word=[B+s+1]+[B+s+2+x for x in tail]
    return best(graph,word)[1]


def check(t,u,e,B):
    x,y=replay(t,e,B),replay(u,e,B)
    assert x!=y,(t,u,e,x,y)
    if e[0]:
        assert (x if e[0]==1 else y)==e[1]

def run(where,build=True):
    with tempfile.TemporaryDirectory(prefix="history-test-") as folder:
        root,a,c=extracted(Path(folder))
    answers=iter(execute(program(root,a,c),where,build))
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
            counts[x,e[0] if e else "same"]+=1
    print("exhaustive",counts)
    assert next(answers)==[]
    def tie(v):
        return {3:{3:0,0:v,1:1,2:5},4:{4:0,0:v,1:5,2:1}}
    e=next(answers)
    assert e[:2]==[1,0] and e[3]==e[4]>0 and e[2]==3*(e[3]+e[4])
    check(tie(3),tie(4),[1,0,6,3,4],5)
    print("sliding control direction, ID, cost, multiplicities",e)
    t={a:{a:0,root:1},c:{c:0,a:1,root:2}}
    assert next(answers)==[]
    more=next(answers)
    check(t,{a:t[a],c:{c:0,a:2,root:2}},more,3)
    less=next(answers)
    check(t,{a:{root:1},c:{c:0,root:2}},less,3)
    print("native shadow removed, charge altered, reach altered",[],more,less)
    assert not list(answers)


if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="substitution-replay-") as folder:
        run(Path(folder),True)
