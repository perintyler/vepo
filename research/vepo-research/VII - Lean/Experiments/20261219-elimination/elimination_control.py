"""Compare executed Lean decisions with independent finite profiles and a disposable graph."""
from pathlib import Path
import os
import json
import sqlite3
import subprocess
import tempfile
from contextlib import closing
from itertools import product
import re

from competition_control import profile
from competition_fixture import fixture


def native(root):
    fixture(root)
    env={k:v for k,v in os.environ.items() if not k.startswith(("GIT_", "VEPO_"))}
    def resolve(ref):
        return json.loads(subprocess.check_output(
            ["vepo","read",ref,"marker","--json"],cwd=root,env=env))["delta_id"]
    base,x=resolve("base"),resolve("x")
    ids=sorted([x,base])
    with closing(sqlite3.connect((root/".vepo/vepo.db").as_uri()+"?mode=ro",uri=True)) as db:
        def parents(c):
            return [a for a, in db.execute(
                "select parent_id from delta_parents where delta_id=?", (c,))]
        assert parents(x)==[base] and parents(base)==[]
        return [[0 if c==d else 1 if d in parents(c) else None for d in ids]
                for c in ids],ids.index(x),ids.index(base)


def program(matrix,x,b):
    table=str(matrix).replace("None","none").replace("0","some 0").replace("1","some 1")
    return """
import CountExamples
open Envelope Envelope.Winners Envelope.Winners.Examples
def bit (p : Bool) := if p then "1" else "0"
def table (n : Nat) : Table := fun x j =>
  match n / (3^(x*2+j)) % 3 with
  | 0 => none
  | d => some (d-1)
def cases : List Word := [[0,0],[0,1],[1,1],[0,0,0]]
def row (n : Nat) := String.join (cases.map fun u =>
  String.join ([0,1].map fun i => bit (can (table n) [0,1] [0,1] u i)) ++
  String.join (cases.map fun v =>
    bit (agree false (table n) [0,1] [0,1] u v) ++
    bit (agree true (table n) [0,1] [0,1] u v)))
#eval IO.println (String.join ((List.range 81).map row))
#eval [possible 4 5,possible 7 5,possible 4 7]
#eval Counts.search [0,1,2] (problem (tri 4 7) [0,1,2,3] [0,1,2] 3)
""" + f"""
def saved : List (List (Option Nat)) := {table}
def actual : Table := fun a c => ((saved[a]?).bind fun r => r[c]?).join
def left : Word := [{x},{x}]
def right : Word := left ++ left
#eval [false,true].map (fun f => full f actual [0,1] [0,1] left right)
#eval (findSuffix actual [0,1] [0,1] right {b}).getD []
"""


def expected():
    suffixes=[()]+[(i,)*j for i in range(2) for j in range(1,5)]
    words=[(0,0),(0,1),(1,1),(0,0,0)]
    for n in range(81):
        v=[(None,0,1)[n//3**i%3] for i in range(4)]
        cases=[profile([v[:2],v[2:]],u,suffixes) for u in words]
        for a,k,_,g,_ in cases:
            for i in range(2):
                yield i in k
            for b,_,_,h,_ in cases:
                yield a==b
                yield g==h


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
        compile_unit("CountExamples")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout,result.stderr)
    return result.stdout.splitlines()


def run(where,build=True):
    with tempfile.TemporaryDirectory(prefix="live-id-") as folder:
        matrix,x,b=native(Path(folder))
    values=execute(program(matrix,x,b),where,build)
    answers="".join("1" if t else "0" for t in expected())
    assert len(values)==5 and values[0]==answers
    assert json.loads(values[1])==[False,False,True]
    a,c,d=map(int,re.fullmatch(r"some \[(\d+), (\d+), (\d+)\]",values[2]).groups())
    assert 0<a<c<d<2*a
    assert min((i+j+k,i,j,k) for i,j,k in product(range(1,13),repeat=3)
               if i<j<k<2*i)==(12,3,4,5)
    assert json.loads(values[3])==[True,False]
    suffix=json.loads(values[4])
    assert b in suffix and set(suffix)<={x,b}
    print("checked",len(answers),"Lean decisions",values[1:3])
    print("native table",matrix,"branch tests",values[3],"witness for",b,suffix)


if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="count-replay-") as folder:
        run(Path(folder))
