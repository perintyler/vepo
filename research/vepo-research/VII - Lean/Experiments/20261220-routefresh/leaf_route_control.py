"""Test shared labels in distinct subtrees and failure on a repeated route."""
from itertools import product
from pathlib import Path
import os
import re
import json
import subprocess
import tempfile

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
        compile_unit("LeafRoute")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()





from itertools import combinations
from functools import lru_cache



from adaptive_spectrum_control import ready,optima
from reward_leaf_control import least
from reward_pin_control import branches

PRE="""
open CutModel CutModel.Alignment.Residual.PairwiseCost.Adaptive
open CutModel.Alignment.Residual.PairwiseCost.Adaptive.SupportGap
open CutModel.Alignment.Residual.PairwiseCost.Adaptive.LeafCount
open CutModel.Alignment.Residual.PairwiseCost.Triples.Rewards
def input (n : Nat) : Bits := fun i => n.testBit i
"""
shared=(0,(1,None,None),(1,None,None))
again=(0,(0,None,None),None)
chain=(0,None,(1,None,(2,None,None)))
sparse=(4,(0,None,None),(1,(4,None,None),None))


def term(p):
    if p is None:
        return "Plan.leaf"
    i,l,r=p
    return f"(Plan.ask {i} {term(l)} {term(r)})"


def path(p,v):
    if p is None:
        return ()
    return (p[0],)+path(p[1+((v>>p[0])&1)],v)


def leaves(p):
    return 1 if p is None else leaves(p[1])+leaves(p[2])


def depth(p):
    return 0 if p is None else 1+max(depth(p[1]),depth(p[2]))


def joint(p,m):
    # Every nonzero earlier test stays nonzero after multiplication by 9.
    # A new term in [-1,1] changes any third difference by at most eight.
    vals=[0]*(1<<m)
    for v in range((1<<m)):
        for i in path(p,v):
            for j,k in combinations([b for b in range(m) if b!=i],2):
                def mixed(u):
                    a,b=1<<j,1<<k
                    y=u&~(a|b)
                    return vals[y]+vals[y|a|b]-vals[y|a]-vals[y|b]
                if mixed(v)!=mixed(v^(1<<i)):
                    continue
                cond=sum(1<<b for b in set(path(p,v))|{j,k})
                sign=-1 if ((v>>j)^(v>>k))&1==0 else 1
                vals=[9*a+(sign if (x^v)&cond==0 else 0) for x,a in enumerate(vals)]
                assert mixed(v)-mixed(v^(1<<i))==-1
    return vals



def restrictions(p,m,vals):
    for mask,v,b in branches(vals):
        predicted=mask.bit_count()>=m-2 or all(mask>>i&1 for i in path(p,v))
        assert ready(b)==predicted
    return 3**m


def run(where,build=True):
    vals=joint(shared,4)
    src="import LeafRoute"+PRE+"""
def plan := PLAN
def costs : Array Int := #TABLE
def idx (v : Bits) := (List.range 4).foldl (fun n i => n+(if v i then 2^i else 0)) 0
def f : Energy := fun x => costs[idx x]!
#eval do
  let qs := demands (List.range 4) plan
  IO.println qs.length
  IO.println (qs.all fun t => decide (t.eval f != 0))
  for x in List.range 16 do
    IO.println (route (input x) plan)
""".replace("TABLE",str(vals)).replace("PLAN",term(shared))
    got=iter(execute(src,where,build))
    assert next(got)=="192" and next(got)=="true"
    for v in range(16):
        assert json.loads(next(got))==list(path(shared,v))
    assert next(got,None) is None and restrictions(shared,4,vals)==81
    assert optima(vals)==(2,2) and least(tuple(vals))==4
    assert path(again,0)==(0,0)
    print("Sibling reuse, 192 probes, 81 restrictions, repeated path excluded")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="leaf-route-") as folder:
        run(Path(folder))
