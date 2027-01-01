"""Check switched networks and pinned covers using independent prices."""
from pathlib import Path
from itertools import combinations,product
from functools import cache
import os
import re
import json
import tempfile
import subprocess
from cycle_control import local,source,distance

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
        compile_unit("CutBatch")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def run(where,build=True):
    local()
    pairs=list(combinations(range(4),2))
    cases=[]
    for signs in product(range(3),repeat=6):
        fs=[(i,j,[5,3,3,5]) if t==1 else (j,i,[3,5,5,3])
            for (i,j),t in zip(pairs,signs) if t]
        cases.append(fs)
    for a in product((-1,0,1),repeat=4):
        cases += [[(0,1,list(a))],[(1,0,list(a)),(1,1,[5,-50,90,-3]),(0,1,[5,3,3,5])]]
    cases.extend([[(0,1,[5,3,3,5]),(1,0,[3,5,5,3])],
                  [(0,1,[5,3,3,5]),(1,2,[5,3,3,5]),(2,0,[5,3,3,5])]])
    src="""
import CutBatch
open CutModel
def bits (x : Nat) : Bits := fun i => x.testBit i
def mask (s : Bits) : Nat := ((List.range 4).filter s).foldl (fun a i => a+2^i) 0
def row (u : List (Nat × Nat × List Int)) := u.map fun (i,j,t) =>
  File.mk i j (fun a b => t[2*a.toNat+b.toNat]!)
def checkRow (fs : List File) (D : SetList) (v : Bits) : List Int :=
  let gs := restrict fs D v
  let base := if (keys gs).all (fun p => p.1==p.2 || decide (delta (group gs p)≤0)) then 1 else 0
  match prepare gs with
  | none => [base,-1]
  | some (s,g) => base :: (mask s : Int) ::
      (List.range 16).map fun x => value g (bits x) (bits 0)
def trial (fs : List File) := [checkRow fs [] (bits 0),
    checkRow fs [0] (bits 0),checkRow fs [0] (bits 1)]
def edge (n : Nat) : List File :=
  ([(0,1),(0,2),(0,3),(1,2),(1,3),(2,3)] : List Pair).zipIdx.filterMap fun (p,i) =>
    match n/(3^(5-i))%3 with
    | 0 => none
    | 1 => some (line p)
    | _ => some ⟨p.2,p.1,fun a b => if a=b then 3 else 5⟩
#eval do
  for n in List.range 729 do
    IO.println (trial (edge n))
#eval do
  for fs in (EXTRA : List (List (Nat × Nat × List Int))) do
    IO.println (trial (row fs))
#eval IO.println ((instances (layout triangle) [0]).map fun c =>
  match c.2 with
  | none => []
  | some (s,g) => (List.range 16).map fun x => value g (flipBits s (bits x)) (bits 0))
""".replace("EXTRA",str(cases[729:]))
    lines=iter(execute(src,where,build))
    def bit(x,i):
        return x>>i&1
    def cost(fs,x):
        return sum(t[2*bit(x,i)+bit(x,j)] for i,j,t in fs)
    def submodular(table,s):
        return all(table[s]+table[s^a^b]<=table[s^a]+table[s^b]
                   for a,b in combinations([1,2,4,8],2))
    positives=0
    for fs in cases:
        results=json.loads(next(lines))
        for result,pin in zip(results,(None,0,1),strict=True):
            prices=[cost(fs,x if pin is None else (x&14)|pin) for x in range(16)]
            ok={s for s in range(16) if submodular(prices,s)}
            b,s,*prices2=result
            assert b==(0 in ok)
            if ok:
                assert s in ok and prices2==[prices[x^s] for x in range(16)]
                positives+=1
            else:
                assert s==-1 and not prices2
        assert (results[1][1]<0)==(results[2][1]<0)
    rows=json.loads(next(lines))
    assert len(rows)==2
    def records(x):
        return sum(distance(source(bit(x,i),bit(x,j)),["// mark\n"]*2)
                   for i,j in ((0,1),(1,2),(2,0)))
    assert sorted(rows)==sorted([[records((x&14)|v) for x in range(16)] for v in (0,1)])
    assert next(lines,None) is None
    print(len(cases)*3,"cases",positives,"compiled, others impossible")
    print("triangle batch prices including offsets match record costs")
    assert all(cost(cases[-2],x)==8 for x in range(16))
    assert min(map(records,range(16)))==11
    # Independently minimize a possibly overlapping cover. The first
    # still-uncovered assignment has to belong to some next region.
    def cover(fs):
        ok=[]
        for d in range(16):
            def valid(v):
                prices=[cost(fs,(x&~d)|v) for x in range(16)]
                return any(submodular(prices,s) for s in range(16))
            values=[v for v in range(16) if v&d==v]
            status={valid(v) for v in values}
            assert len(status)==1
            if True in status:
                ok.append(d)
        smallest=min(d.bit_count() for d in ok)
        masks=[sum(1<<x for x in range(16) if x&d==v)
               for d in ok if not any(e!=d and e&d==e for e in ok)
               for v in range(16) if v&d==v]
        @cache
        def search(rem):
            if rem==0:
                return 0
            return 1+min(search(rem&~mask) for mask in masks if mask&(rem&-rem))
        # A nonmaximal region can always be enlarged to a maximal one.
        optimum=search(65535)
        assert optimum==2**smallest
        return optimum
    counts=[cover(fs) for fs in cases[:729] if all(i<j for i,j,t in fs)]
    assert len(counts)==64 and max(counts)==4 and cover(cases[-1])==2
    print("64 four-vertex simple graphs, region minima",
          {k:counts.count(k) for k in set(counts)})

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="quotient-cut-") as folder:
        run(Path(folder))
