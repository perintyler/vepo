"""Replay signed comparisons from a saved winning-word suite."""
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
        compile_unit("PriceReport")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def run(where,build=True):
    with tempfile.TemporaryDirectory(prefix="pricing-history-") as folder:
        root,a,c=hist.extracted(Path(folder))
    excerpt=hist.program(root,a,c)
    src="""
import PriceReport
open Envelope Envelope.Winners Envelope.Prices Envelope.Pricing
def compareAll (t : Table) : Oracle := fun w =>
  let ks := (List.range 3).filter (fun j => w.all (fun x => (t x j).isSome))
  ks.foldl (fun p j => if total t w j < p.2 then (j,total t w j) else p) (99,1000000)
def showAnswer (ps : List (Nat × Int)) :=
  ps.map (fun z => [Int.ofNat z.1,z.2])
def takePos (m n : Nat) := List.replicate (m-4) 3 ++ List.replicate (n-4) 4
#eval do
  for b in [false,true] do
    let t := tight b
    let xs := bank Guarded.localQuery t [3,4] [0,1,2]
    for m in List.range 9 do
      for n in List.range 9 do
        let u := takePos m n
        let v := takePos (8-m) (8-n)
        let qs := queries xs [3,4] u v
        IO.println [qs.length, (qs.map List.length).sum]
        IO.println (showAnswer (report (compareAll t) xs [3,4] u v))
#eval showAnswer (answer observed seeds [3,4] [3] [])
#eval showAnswer (report observed seeds [3,4] [3] [])
#eval showAnswer (report observed [] [3] [] [])
""" + excerpt[excerpt.index("def native"):excerpt.index("def compareNative")]+f"""
#eval do
  let t := native 1
  let xs := bank Guarded.localQuery t [{a},{c}] [0,1,2]
  IO.println ((queries xs [{a},{c}] [] [{a},{c}]).length)
  IO.println (showAnswer (report (compareAll t) xs [{a},{c}] [] [{a},{c}]))
"""
    lines=iter(execute(src,where,build))
    jobs=0
    ties=0
    for b in [0,1]:
        for x in range(-4,5):
            for y in range(-4,5):
                m,n=json.loads(next(lines))
                assert m==3 and n>=6
                jobs+=m
                costs=[x*(2+b)+y*(3-b),x+4*y,4*x+y]
                goal=[[j,n] for j,n in enumerate(costs) if n==min(costs)]
                assert sorted(json.loads(next(lines)))==goal
                ties+=len(goal)>1
    assert json.loads(next(lines))==[[1,1],[1,1]]
    assert json.loads(next(lines))==[[1,1]]
    assert json.loads(next(lines))==[]
    assert int(next(lines))==1 and json.loads(next(lines))==[[a,-1]]
    assert not list(lines)
    print("directions 162, ties",ties,"jobs",jobs)
    print("different owner, raw duplicate, deduplication, empty and native passed")


if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="pricing-check-") as folder:
        run(Path(folder))
