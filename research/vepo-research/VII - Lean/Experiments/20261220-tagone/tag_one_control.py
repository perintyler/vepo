"""Read the query from a disposable Vepo fork and check the Lean decoder."""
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
        compile_unit("TagOne")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()





from itertools import combinations
from functools import lru_cache




from end_query_control import count,decorate,decode
from adaptive_five_control import native

def run(where,build=True):
    rows=[]
    for d in [4,5,6,8,16]:
        for t in [(),(1,),(0,1,1),(1,0,1,0,1),(1,)*7,(1,)*3+(0,)+(1,)*3,
                  (1,)*4+(0,)+(1,)*4,(1,)*6+(0,)+(1,)*6]:
            rows.append((t,d))
    src="""import TagOne
open EndTrim.Tags
def showQuery (ms : List Bool) (d : Nat) : IO Unit := do
  IO.println ((instanceWord ms d).map Bool.toNat)
  IO.println (width ms d)
#eval do
"""
    for t,d in rows:
        src+="  showQuery "+str(list(map(bool,t))).lower()+" "+str(d)+"\n"
    got=iter(execute(src,where,build))
    files={"target":[d for t,d in rows]}
    for i,(t,d) in enumerate(rows):
        out=json.loads(next(got))
        L=int(next(got))
        assert L==len(t)+d.bit_length()+4
        assert out==list(decorate(t,d,L,2*L+1,3*L))
        assert len(out)==7*len(t)+2*d+6*(d.bit_length()-1)+31
        files[f"query-{i}"]=out
    assert next(got,None) is None
    stored=native(files)
    assert stored==files
    tests="import TagOne\nopen EndTrim.Tags\n#eval do\n"
    values=[]
    seen=0
    for i,(t,d) in enumerate(rows):
        n,k=count(stored[f"query-{i}"],stored["target"][i])
        seen+=k
        old=0
        for a,b,sign in [(d-1,d,1),(d,d-1,1),(d,d,-1),(d-1,d-1,-1)]:
            v,k=count((0,)*a+t+(0,)*b,d)
            seen+=k
            old+=sign*v
        L=len(t)+d.bit_length()+4
        assert decode(n,L)==old
        tests+=f"  IO.println (recoverCount {str(list(map(bool,t))).lower()} {d} {n})\n"
        values.append(old)
        if i==5:
            print("Worked example",L,len(stored[f"query-{i}"]),n,old)
    assert list(map(int,execute(tests,where,False)))==values and max(values)>1
    print(len(rows),"queries decoded from LF readback,",sum(v>0 for v in values),
          "positive,",seen,"parser subset visits, range",min(values),max(values))

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="tag-one-") as folder:
        run(Path(folder))
