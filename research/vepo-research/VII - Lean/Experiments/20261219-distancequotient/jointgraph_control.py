"""Check simultaneous distance realizations and graph components via exhaustive small graphs."""
from pathlib import Path
from itertools import product,combinations_with_replacement,combinations
import os
import re
import json
import tempfile
import subprocess
from history_control import extracted
from pool_control import child,rows
from double_control import observe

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
        compile_unit("QuotientLaw")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




from history_control import best

from rewire_control import distances

def acyclic(g):
    reach=distances(g)
    return all(i not in reach[j] for i,row in enumerate(g) for j in row)

def run(where,build=True):
    with tempfile.TemporaryDirectory(prefix="spare-history-") as folder:
        root,a,c=extracted(Path(folder))
    def graph(e):
        return [[j for x,j in e if i==x] for i in range(3)]
    edges=list(product(range(3),repeat=2))
    graphs=[frozenset(e for i,e in enumerate(edges) if n>>i&1) for n in range(512)]
    table={g:distances(graph(g)) for g in graphs}
    def key(g,l):
        return tuple(tuple(table[g][i].get(j,99) for j in range(3)) for i in range(l))
    tables={l:sorted({key(g,l) for g in graphs}) for l in (1,2)}
    dags={g for g in graphs if acyclic(graph(g))}
    src="""
import QuotientLaw
open Envelope Envelope.Rewire.Geometry.Fixed.Jump
def asTable (rows : List Word) : Winners.Table := fun i j =>
  let d := ((rows[i]?).getD [])[j]?.getD 99
  if d=99 then none else some d
def bit (x : Bool) := if x then 1 else 0
def report (r : Request) : IO Unit := do
  IO.println [bit (possible r),bit (acyclic r)]
  if acyclic r then IO.println ((List.range r.bound).map (construct r))
def quotient (ids : Word) (ts : List (List Word)) : IO Unit := do
  for a in ts do
    for b in ts do
      IO.println ([false,true].map fun d => bit (insertTest ids 3 d (asTable a) (asTable b)))
#eval do
  report ⟨[],0,asTable [],asTable [],[]⟩
  report arcLoss
  report knot
  report ⟨[0],3,asTable [[0,99,99]],asTable [[0,1,2]],[(0,1),(1,2),(0,1)]⟩
  report ⟨[],1,asTable [],asTable [],[(1,0)]⟩
  let ts := [1,2,99].flatMap fun x => [1,2,99].map fun y => [[0,x,y]]
  for a in ts do
    for b in ts do
      for i in List.range 3 do
        for j in List.range 3 do
          report ⟨[0],3,asTable a,asTable b,[(i,j)]⟩
  quotient [0] CASEONE
  quotient [0,1] CASETWO
""".replace('CASEONE',json.dumps(tables[1])).replace('CASETWO',json.dumps(tables[2]))
    lines=iter(execute(src,where,build))
    def read():
        return json.loads(next(lines))
    assert [read(),read(),read(),read()]==[[1,1],[],[0,0],[1,0]]
    assert read()==[1,1]
    w=read()
    assert 1 not in w[0] and 2 not in w[1]
    w[0].append(1)
    w[1].append(2)
    assert acyclic(w) and distances(w)[0]=={0:0,1:1,2:2}
    assert read()==[0,0]
    supported=set()
    safe=set()
    for g in graphs:
        for e in set(edges)-g:
            h=g|{e}
            test=(key(g,1),key(h,1),e)
            supported.add(test)
            if h in dags:
                safe.add(test)
    for x,y,u,v in product((1,2,99),repeat=4):
        for e in edges:
            test=(((0,x,y),),((0,u,v),),e)
            ok,dag=read()
            assert [ok,dag]==[test in supported,test in safe]
            if dag:
                g=frozenset((i,j) for i,row in enumerate(read()) for j in row)
                assert e not in g and (g|{e}) in dags
                assert test==(key(g,1),key(g|{e},1),e)
    print("729 patch tests plus 5 controls, unrestricted",len(supported),"DAG",len(safe))
    def reach(adj,g):
        stack=[g]
        found={g}
        for x in stack:
            for y in adj[x]-found:
                found.add(y)
                stack.append(y)
        return found
    paircount=0
    for l in (1,2):
        outputs={g:tuple(best(t,w) for n in range(2,8)
                    for w in combinations_with_replacement(range(l),n)) for g,t in table.items()}
        answers={(t,u):read() for t in tables[l] for u in tables[l]}
        for dag,world in enumerate((set(graphs),dags)):
            direct={g:set() for g in world}
            coarse={key(g,l):set() for g in world}
            moves=set()
            for g in world:
                for e in set(edges)-g:
                    h=g|{e}
                    if h in world and outputs[g]==outputs[h]:
                        moves.add((key(g,l),key(h,l)))
                        direct[g].add(h)
                        direct[h].add(g)
            assert moves=={p for p,v in answers.items() if v[dag]}
            for t,u in moves:
                coarse[t].add(u)
                coarse[u].add(t)
            sample=[g for g in world if all(i!=j for i,j in g)]
            for i,g in enumerate(sample):
                d=reach(direct,g)
                q=reach(coarse,key(g,l))
                for h in sample[i+1:]:
                    assert (h in d)==(key(h,l) in q)
                    paircount+=1
            if l==1:
                g=frozenset(((0,1),(0,2),(1,2)))
                h=frozenset(((0,1),))
                assert key(h,l) in coarse[key(g,l)] and h in reach(direct,g)
                assert all(key(u,l)!=key(h,l) for u in direct[g])
            print(l,"sources DAG",dag,"insertion pairs",len(moves))
    assert paircount<10000 and not list(lines)
    print(paircount,"component comparisons, one-step countercontrol passed")
    t={a:{a:0,root:1},c:{c:0,a:1,root:2}}
    assert observe(t,[a,c])==([c],a,None)
    print("native parent and maximal absence passed")


if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="jump-") as folder:
        run(Path(folder))
