"""Compare actual Lean parent maps with the edge subdivision and its controls."""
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
        compile_unit("RelayLegal")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()





from attached_legal_control import layout
def routes(p,h):
    r={i:set(v) for i,v in enumerate(h)}
    for x,ps in p.items():
        assert all(y in r for y in ps)
        r[x]={(x,0)}|{(c,n+1) for y in ps for c,n in r[y]}
    return r


def routed(B,s,a):
    p=layout(B,s,a)
    k=max(p)+1
    direct={k+x:[y] for x in p for y in p[x] if y<B}
    return k,direct|{x:[y if y>=B else k+x for y in p[x]] for x in p}


def clean(p,h):
    r=routes(p,h)
    return all(1<=len(v)<=2 and len(set(v))==len(v) and
               all(a==b or all(c!=b for c,_ in r[a]) for a,b in product(v,repeat=2))
               for v in p.values())


def run(where,build=True):
    src="""import RelayLegal
open Envelope Envelope.Attached Envelope.Routed
#eval do
  for B in [3,10] do
    for s in List.range 9 do
      for a in List.range 2 do
        let e := wired (fun i => i<2) B s a
        let K := B+2*s+4
        let f := route e B K
        let dom := List.range' B (2*s+4)
        let keys := (dom.filter (fun i => (e.parents i).any (· < B))).map (K+·)
        IO.println ((keys ++ dom).map (fun z => z :: f.parents z))
"""
    got=iter(execute(src,where,build))
    h=[[(0,0)],[(1,0)]]
    total=0
    for B,s,a in product([3,10],range(9),range(2)):
        _,p=routed(B,s,a)
        assert json.loads(next(got))==[[x]+ys for x,ys in p.items()]
        assert clean(p,h) and not clean(layout(B,s,a),h)
        total+=1
    assert next(got,None) is None
    print(total,"routed parent maps match, unmodified probes all comparable")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="relay-1-") as folder:
        run(Path(folder))
