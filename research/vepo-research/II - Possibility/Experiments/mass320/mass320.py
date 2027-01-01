from visit_proof import components,implications
from order_blocks import Work
from pathlib import Path
from hashlib import sha256
from math import prod
from collections import Counter,defaultdict
import json
def inputs():
    raw=(Path(__file__).parent.parent/'certificate317'/'data.json').read_bytes()
    assert sha256(raw).hexdigest()=='3f93538a75a737f16e90798ebd3b7fb27368335041466ce491f624fef45a84d0'
    d=json.loads(raw)
    return set(range(1,len(d['p'])+1)),tuple(map(tuple,d['c']))
def quotient(V,C,w):
    G=implications(V,C,w)
    rep={i:min(row)for row in components(G,w)for i in row}
    S=set()
    for c in C:
        r={rep[i]if i>0 else -rep[-i]for i in c}
        if not any(-i in r for i in r):S.add(tuple(sorted(r)))
    return set(rep.values()),tuple(sorted(S))
def split(C,w):
    groups={}
    def find(i):
        if i not in groups:groups[i]=i
        while groups[i]!=i:
            groups[i]=groups[groups[i]]
            i=groups[i]
        return i
    w.charge("split",sum(map(len,C)))
    for c in C:
        a=find(abs(c[0]))
        for x in c[1:]:groups[find(abs(x))]=a
    out=defaultdict(list)
    for c in C:out[find(abs(c[0]))].append(c)
    return list(map(tuple,out.values()))
def support(C):return {abs(i)for c in C for i in c}
def restrict(C,fix,w):
    selected=set(fix)
    while True:
        if any(-i in selected for i in selected):return None,0
        R=set()
        units=set()
        w.charge("scan",sum(map(len,C)))
        for c in C:
            if not any(x in selected for x in c):
                r=tuple(x for x in c if -x not in selected)
                if not r:return None,0
                if len(r)==1:units.add(r[0])
                else:R.add(r)
        if not units:return tuple(sorted(R)),len(selected)
        selected.update(units)
        C=R
def count(V,C,w):
    cache={}
    def solve(C,depth):
        w.charge('calls',1,100000)
        if depth>100:raise OverflowError("depth")
        w["depth"]=max(depth,w["depth"])
        if C in cache:
            w['hits']+=1;return cache[C]
        scores=Counter(abs(i)for c in C for i in c)
        v=max(scores,key=scores.get)
        w.charge('branch',1,100000)
        total=0
        for x in [v,-v]:
            R,n=restrict(C,[x],w)
            if R is None:continue
            k=len(scores)-n-len(support(R))
            assert k>=0
            total+=(1<<k)*prod(solve(part,depth+1)for part in split(R,w))
        w.charge('stored',sum(map(len,C)),1000000)
        cache[C]=total
        return total
    R,n=restrict(C,[],w)
    if R is None:return 0
    return (1<<(len(V)-n-len(support(R))))*prod(solve(part,0)for part in split(R,w))
if __name__=='__main__':
    V,C=inputs()
    for mode in (0,1):
        w=Work()
        U,R=quotient(V,C,w)if mode else (V,C)
        parts=split(R,w)
        print('shape',mode,len(U),len(R),len(U-support(R)),len(parts),sorted([len(support(row))for row in parts],reverse=True)[:12],w,flush=True)
        try:
            z=count(U,R,w)
            print('answer',z,z.bit_length(),w)
        except OverflowError as e:print('capped',e,w)

