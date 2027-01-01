"""Compare hitting-set minima, chosen values and worst-case branching."""
from itertools import product
from pathlib import Path
import os
import re
import json
import subprocess
import tempfile

from alternating_control import lcs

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
        compile_unit("RewardReduction")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




from reward_file_control import FAMILIES,PRE,dim,price,bias
from adaptive_spectrum_control import ready,optima
from itertools import combinations
from functools import lru_cache


from reward_pin_control import table,branches


def run(where,build=True):
    triples=list(map(list,combinations(range(5),3)))
    src="import RewardReduction"+PRE+"""
def triples : Graph := TRIPLES
#eval do
  for n in List.range 1024 do
    let es := (triples.zipIdx.filter (fun (q : SetList × Nat) => Nat.testBit n q.2)).map Prod.fst
    let ds := front es (List.range 5) 3 []
    IO.println ((ds.map List.length).foldl min 6)
""".replace('TRIPLES',str(triples))
    got=iter(execute(src,where,build))
    for i in range(1024):
        es=[e for j,e in enumerate(triples) if i>>j&1]
        k=min(d.bit_count() for d in range(32) if all(any(d>>j&1 for j in e) for e in es))
        assert int(next(got))==k
        if all(4 not in e for e in es):
            assert optima(table(es))==(k,k)
    assert next(got,None) is None
    for es in FAMILIES:
        vals=table(es)
        k=min(d.bit_count() for d in range(len(vals))
              if all(sum(not (d>>j&1) for j in set(e))<=2 for e in es))
        assert optima(vals)==(k,k)
        picked=min(d.bit_count() for d,v,b in branches(vals) if ready(b))
        hit=min(d.bit_count() for d in range(len(vals))
                if all(len(set(e))<=2 or any(d>>j&1 for j in e) for e in es))
        assert picked==hit
        if es==[list(range(6))]:
            assert picked==1 and k==4
    print("1024 five-label hypergraphs, 12 general families, six-way case chosen 1 vs worst 4")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="reward-cover-") as folder:
        run(Path(folder))
