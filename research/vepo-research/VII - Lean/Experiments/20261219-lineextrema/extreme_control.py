"""Direct subsequence control for signed interactions with arbitrary shared gaps."""
from pathlib import Path
from itertools import product
import os
import re
import tempfile
import subprocess
from functools import cache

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
        compile_unit("RecordExtremes")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




@cache
def subs(t):
    if not t:
        return {""}
    s=subs(t[:-1])
    return s|{x+t[-1] for x in s}

@cache
def dist(t,u):
    return len(t)+len(u)-2*max(map(len,subs(t)&subs(u)))

def limit(a,b,p,q):
    return max(min(len(b),len(p)),min(len(q),len(a)))

def check(t,w,a,b,p,q):
    d=dist(t,a+w+b)+dist(t,p+w+q)-dist(t,a+w+q)-dist(t,p+w+b)
    assert d%2==0 and -2*limit(a,b,p,q)<=d<=2*limit(a,q,p,b)
    return d

def run(where,build=True):
    tiny=["","A","B"]
    short=tiny+["".join(w) for w in product("AB",repeat=2)]
    targets=short+["".join(w) for w in product("AB",repeat=3)]
    counts=[check(*v) for v in product(targets,short,tiny,tiny,tiny,tiny)]
    assert set(counts)=={-2,0,2}
    print(len(counts),"binary cases")
    base=("G","A","B","CMM","DMM")
    examples=[(s,*base) for s in ("BC","","M","MM","DCMM","AGDMMCMMGB")]
    examples.extend([("AAAA","B","B","B","AAAA","AAAA"),("AA","","B","AA","AA","B"),
                     ("A","A","A","A","AAA","AAA"),("ABAB","BBAB","B","A","ABA","BAA")])
    symbols=dict(zip("ABCDGM",["some 0","some 1","some 2","some 3","some 4","none"]))
    def word(t):
        return "["+",".join(map(symbols.get,t))+"]"
    src="import RecordExtremes\nopen CutModel.Alignment\n"
    for words in examples:
        src+="#eval delta "+" ".join(map(word,words))+"\n"
    ds=list(map(int,execute(src,where,build)))
    assert ds==[check(*v) for v in examples]
    assert ds[:9]==[-2,0,2,4,6,6,8,-4,0]
    print(examples,ds)

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="record-extrema-") as folder:
        run(Path(folder))
