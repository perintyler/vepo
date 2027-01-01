"""Compare adaptive marker answers over raw and joint keys on a disposable repository."""
from pathlib import Path
import os
import re
import subprocess
import tempfile
import json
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
        compile_unit("JointTransfer")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def run(where,build=True):
    with tempfile.TemporaryDirectory(prefix="joint-vepo-") as folder:
        root=Path(folder)
        fixture.fixture(root)
        env={k:v for k,v in os.environ.items() if not k.startswith(("GIT_","VEPO_"))}
        def read(ref):
            return json.loads(subprocess.check_output(["vepo","read",ref,"marker","--json"],
                                                     cwd=root,env=env,timeout=30))
        records=[read(ref) for ref in ("base","aa","bb","cc")]
        assert all(read(d["delta_id"])==d for d in records)
        values=[int(d["content"]) for d in records]
        assert values==[0,1,1,0]
    src="""import JointTransfer
open Occupancy.Posterior.Combined
def marker : List Nat := VALUES
def pop (b : Bool) := if b then [0,1,2,2,3] else [0,1,1,2,3]
def code (x : Nat) := (marker[x]?.getD 9,decide (x=3))
def obs (z : Nat × Bool) (q : Bool) := if q && z.2 then 7 else z.1
def next (m : Bool) (v : Except Nat Nat) := match v with
  | .error _ => false
  | .ok a => if a=1 then !m else true
def stream : List (Except Nat Nat) := [.ok 0,.ok 3,.error 8,.ok 1,.ok 2,.ok 3,.ok 0]
def render (s : List (Bool × Except Nat Nat)) :=
  s.map fun p => (if p.1 then 10 else 0) + (match p.2 with | .error d => d | .ok v => v)
#eval do
  let k := joint [false,true] pop code
  IO.println (render (Cache.interact (obs ∘ code) id next false stream))
  IO.println (render (Cache.interact (fun z : (Nat × Bool) × List Nat => obs z.1) id next false (stream.map (Cache.raw k))))
  IO.println (([0,1,2,3].map k).eraseDups.length)
  IO.println (([0,1,2,3].map code).eraseDups.length)
""".replace("VALUES",str(values))
    lines=execute(src,where,build)
    expected=[]
    mode=False
    for x in [0,3,None,1,2,3,0]:
        y=8 if x is None else 7 if mode and x==3 else values[x]
        expected.append(10*mode+y)
        mode=False if x is None else (not mode if y==1 else True)
    assert lines==[str(expected)]*2+["4","3"],lines
    print("marker transcript",expected,"injected 7 refusal, 8 acquisition error, widths 4 and 3")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="jointcache-") as folder:
        run(Path(folder))
