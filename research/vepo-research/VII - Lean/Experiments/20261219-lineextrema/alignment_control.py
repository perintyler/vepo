"""Enumerate all reachable simultaneous score rows and cross-check shortest witnesses."""
from pathlib import Path
from collections import deque,Counter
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
        compile_unit("RecordNine")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




words=["AGB","AGDMM","CMMGB","CMMGDMM"]
alphabet="ABCDGM"

def update(row,w,c):
    v=[0]
    for i,t in enumerate(w):
        v.append(max(v[-1],row[i+1],row[i]+(c==t)))
    return tuple(v)

def profile(state):
    return tuple(row[-1] for row in state)

def costs(p):
    return tuple(len(w)-2*m for m,w in zip(p,words))

def normalize(p):
    d=costs(p)
    return tuple(x-d[0] for x in d[1:])

def mixed(v):
    return v[2]-v[1]-v[0]

def search():
    start=tuple((0,)*(1+len(w)) for w in words)
    names={start:""}
    queue=deque([start])
    profiles={}
    forms={}
    while queue:
        s=queue.popleft()
        p=profile(s)
        profiles.setdefault(p,names[s])
        forms.setdefault(normalize(p),names[s])
        for c in alphabet+"?":
            t=tuple(update(row,w,c) for row,w in zip(s,words))
            if c=="?":
                assert t==s
            if t not in names:
                assert len(names)<50000
                names[t]=names[s]+c
                queue.append(t)
    for label,data in [("states",names),("profiles",profiles),("normalized",forms)]:
        k=max(map(len,data.values()))
        print(label,len(data),"max length",k,"example",next(v for v in data.values() if len(v)==k))
    print("multiplicities",Counter(map(mixed,forms)))
    for r in sorted(set(map(mixed,forms))):
        print(r,next((k,v) for k,v in forms.items() if mixed(k)==r))
    return names,profiles,forms


def masks(w):
    return {c:sum(1<<i for i,v in enumerate(w) if c==v) for c in alphabet+"?"}

def bits(row):
    return sum((b-a)<<i for i,(a,b) in enumerate(zip(row,row[1:])))

def bitstep(v,m):
    t=v|m
    return t&~(t-((v<<1)|1))

def subsequences(w):
    s={""}
    for c in w:
        s|={x+c for x in s}
    return sorted(s,key=len,reverse=True)

def aligns(x,y):
    it=iter(y)
    return all(c in it for c in x)

def run(where,build=True):
    states,profiles,forms=search()
    assert (len(states),len(profiles),len(forms))==(2736,180,68)
    assert [max(map(len,r.values())) for r in (states,profiles,forms)]==[12,10,8]
    assert set(map(mixed,forms))=={-2,0,2,4,6}
    ms=list(map(masks,words))
    subs=list(map(subsequences,words))
    catalog={tuple(map(bits,s)):v for s,v in states.items()}
    assert len(catalog)==len(states)
    by_name={t:s for s,t in states.items()}
    for s,t in states.items():
        b=tuple(map(bits,s))
        assert profile(s)==tuple(next(len(z) for z in us if aligns(z,t)) for us in subs)
        for c in alphabet+"?":
            u=tuple(bitstep(v,m[c]) for v,m in zip(b,ms))
            assert u==tuple(bits(update(row,w,c)) for row,w in zip(s,words))
            assert len(catalog[u])<=len(t)+1
        if t:
            assert b==tuple(bitstep(bits(r),m[t[-1]]) for r,m in zip(by_name[t[:-1]],ms))
    examples=["","M","MM","BC","DCMM","AGDMMCMMGB","ACMMGDMMB","ACGBMMGDMM","AGBMGDMM"]
    symbols=dict(zip("ABCDGM?",["some 0","some 1","some 2","some 3","some 4","none","some 5"]))
    def word(t):
        return "["+",".join(map(symbols.get,t))+"]"
    src="""import RecordNine
open CutModel.Alignment
#eval do
  for y in (EXAMPLES : List CutModel.Records.Word) do
    IO.println (sources.map (score y))
""".replace("EXAMPLES","["+",".join(map(word,examples))+"]")
    for t,line in zip(examples,execute(src,where,build),strict=True):
        p=json.loads(line)
        assert p==[next(len(z) for z in us if aligns(z,t)) for us in subs]
        print(repr(t),p,mixed(normalize(p)))
    print("checked",len(states)*7,"transitions")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="lf-rows-") as folder:
        run(Path(folder))
