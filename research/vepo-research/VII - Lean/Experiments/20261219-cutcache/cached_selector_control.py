"""Verify explicit selector prices and their visible projection."""
from pathlib import Path
from itertools import product,combinations
import os
import re
import json
import tempfile
import subprocess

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
        compile_unit("CutLookupLaw")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,timeout=90,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def run(where,build=True):
    src="""
import CutLookupLaw
open CutModel CutModel.Selector
def exportFile (f : File) : List Int :=
  [f.i,f.j,f.tab false false,f.tab false true,f.tab true false,f.tab true true]
def bits (n : Nat) : Bits := fun i => n.testBit i
def traceOf (k : Nat) (z : Bits) :=
  (Trace.log z (Residue.scan (pins k))).map Bool.toNat
#eval do
  for k in List.range 5 do
    IO.println ((files k).map exportFile)
    IO.println (traceOf k (pattern k))
    for i in List.range (2^(k+1)) do
      let x := lift k (i/2) (setAt (k+i) (!(pattern k (k+i))) (pattern k))
      IO.println [price (files k) x,((traceOf k x).count 0 : Int)]
    if k≤1 then
      let fs := files k
      let sig := fun x : Bits => (List.range (k+4*2^k)).map fun j => (x j).toNat
      IO.println (Option.toList ((optimize fs (List.range k)).map sig))
      IO.println (Option.toList ((Cached.optimize fs (List.range k)).map sig))
    if k≤2 then
      match Cached.optimize (files k) (List.range k) with
      | none => IO.println "[]"
      | some x => IO.println [price (files k) x]
#eval do
  for n in List.range 10 do
    let es := Cached.disjoint n
    match Cached.build es with
    | none => IO.println "[]"
    | some bs =>
      let j := 2*n+1
      IO.println [(Cached.literal es j).2,(Cached.measured bs j).2]
"""
    rows=iter(execute(src,where,build))
    read=lambda:json.loads(next(rows))
    checked=0
    for k in range(5):
        n=2**k
        fs=read()
        assert len(fs)==(3+2*k)*n
        assert read()==[1]*(2*n)
        for i in range(2*n):
            assert read()==[-1,1]
        if k<=1:
            old,new=read(),read()
            assert old==new and len(old)==1
        if k<=2:
            assert read()==[-1]
        edges={}
        for i,j,a,b,c,d in fs:
            key=tuple(sorted((i,j)))
            edges[key]=edges.get(key,0)+a+d-b-c
        def ok(pins):
            adj=[[] for _ in range(k+4*n)]
            for (i,j),d in edges.items():
                if not d or i in pins or j in pins:
                    continue
                adj[i].append((j,d>0))
                adj[j].append((i,d>0))
            labels={}
            for root in range(len(adj)):
                if root in labels:
                    continue
                labels[root]=0
                todo=[root]
                while todo:
                    i=todo.pop()
                    for j,b in adj[i]:
                        x=labels[i]^b
                        if j in labels and labels[j]!=x:
                            return False
                        if j not in labels:
                            labels[j]=x
                            todo.append(j)
            return True
        assert ok(range(k))
        if k<=3:
            assert not any(ok(pins) for r in range(k) for pins in combinations(range(k+4*n),r))
        if k<=2:
            outputs=set()
            for sel in range(n):
                for xs in product((0,1),repeat=2*n):
                    value=0
                    for j in range(n):
                        def local(r,s):
                            x=[sel>>i&1 for i in range(k)]+list(xs)+[0]*(2*n)
                            x[k+2*n+2*j:k+2*n+2*j+2]=[r,s]
                            return sum(t[2*x[i]+x[l]] for i,l,*t in
                                       fs[j*(3+2*k):(j+1)*(3+2*k)])
                        value+=min(local(r,s) for r,s in product((0,1),repeat=2))
                    assert value==(-1 if xs[2*sel:2*sel+2]!=(1,0) else 0)
                    if value==-1:
                        outputs.add(xs)
                    checked+=1
            assert len(outputs)==2**(2*n)-1 and (1,0)*n not in outputs
        print("selector bits",k,"visible",2*n,"files",len(fs))
    print(checked,"fixed-selector visible assignments with independent hidden minima")
    for n in range(10):
        assert read()==[3**n,1+n]
    print("disjoint equation evaluation counts verified up to 9")
    assert next(rows,None) is None

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="cut-selector-") as folder:
        run(Path(folder))
