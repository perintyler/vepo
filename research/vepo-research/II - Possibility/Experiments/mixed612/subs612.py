from collections import Counter,defaultdict
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
from random import Random
from attached_rules import TRUE
from order_blocks import Work

offset=10000
def inputs():
    path=Path(__file__).parent.parent/'compose584/main.log'
    assert sha256(path.read_bytes()).hexdigest()=='ea13779500f8e51c7fee7b9abc689756d74d1d2362313045015527e3d615aa68'
    K,n,_,variables,C,_,H,R=json.loads(path.read_text().splitlines()[0][6:])
    D={j:tuple(K[j][2:4]) for j in sorted(H)}
    assert max(variables)<offset and offset+max(H)<TRUE
    L,N=[{j for j in D if t[j]} for t in R]
    assert L|N==set(D)
    return variables,list(map(tuple,C)),D,L,N

def project(variables,C,D,w):
    at=defaultdict(set)
    live=set()
    literals=0
    watch=defaultdict(set)
    watches={}
    def erase(row):
        nonlocal literals
        live.remove(row)
        literals-=len(row)
        for t in row:at[t].remove(row)
        if row:watch[watches.pop(row)].remove(row)
    def insert(c):
        nonlocal literals
        s=set(c)-{-TRUE}
        if TRUE in s or any(-t in s for t in s):return
        row=tuple(sorted(s))
        if row in live or () in live:return
        for t in row:
            w.charge('forward',len(watch[t]))
            if any(len(r)<len(row) and s.issuperset(r) for r in watch[t]):
                w['skipped']+=1
                return
        if row:
            v=min(row,key=lambda t:len(at[t]))
            w.charge('backward',len(at[v]))
            for r in list(at[v]):
                if s.issubset(r):
                    w['removed']+=1
                    erase(r)
            watch[v].add(row)
            watches[row]=v
        if len(live)>=100000 or literals+len(row)>1000000:raise OverflowError('working rows')
        live.add(row)
        literals+=len(row)
        for t in row:at[t].add(row)
        w['peak']=max(w['peak'],len(live))
        w['cells']=max(w['cells'],literals)
        w['width']=max(w['width'],len(row))
    for c in C:insert(c)
    for j,pair in D.items():
        for t in pair:insert((-offset-j,t))
    archive=[]
    hidden=set(variables)
    def score(i):
        a,b=len(at[i]),len(at[-i])
        return a*b,a+b,i
    while hidden:
        w.charge('order',len(hidden))
        i=min(hidden,key=score)
        hidden.remove(i)
        pos,neg=sorted(at[i]),sorted(at[-i])
        w.charge('pairs',len(pos)*len(neg),1000000)
        w.charge('archive',len(pos),200000)
        w.charge('archive_literals',sum(map(len,pos)),1500000)
        archive.append((i,pos))
        for c in pos+neg:erase(c)
        for a in pos:
            for b in neg:
                w.charge('resolve',len(a)+len(b))
                insert((set(a)|set(b))-{i,-i})
    assert all(t<=-offset for c in live for t in c)
    return {tuple(sorted(-t-offset for t in c)) for c in live},archive

def minimal(Q,w):
    kept=set()
    for c in sorted(Q,key=lambda a:(len(a),a)):
        if len(c)<13:
            drop=False
            for i in range(len(c)):
                w.charge('subset',1)
                for s in combinations(c,i):
                    w.charge('tested',1)
                    if s in kept:
                        drop=True
                        break
                if drop:break
        else:
            w.charge('wide',len(c)*len(kept))
            drop=any(set(r)<=set(c) for r in kept)
        if not drop:kept.add(c)
    return kept

def verify(archive,S,C,D,w):
    x={offset+j:j in S for j in D}
    x[TRUE]=True
    def sign(t):return x[abs(t)]==(t>0)
    for i,pos in reversed(archive):
        w.charge('recover',1+len(pos))
        x[i]=any(all(not sign(t) for t in row if t!=i) for row in pos)
    w.charge('check',len(C)+len(S))
    assert all(any(sign(t) for t in row) for row in C)
    assert all(all(sign(t) for t in D[j]) for j in S)
    return {j for j in D if all(sign(t) for t in D[j])}

def main():
    V,C,D,L,N=inputs()
    print('physical',len(V),len(C),len(D),len(L),len(N),Counter(map(len,C)))
    w=Work()
    try:
        out,A=project(V,C,D,w)
        print('raw',len(out),Counter(map(len,out)))
        Q=minimal(out,w)
        print('minimal',len(Q),Counter(map(len,Q)))
        assert all(set(c)&(L-N) and set(c)&(N-L) for c in Q)
        for k in sorted(set(map(len,Q))):
            print('example',k,min(c for c in Q if len(c)==k))
        print('scope',len(set(t for c in Q for t in c)),Counter(t for c in Q for t in c).most_common(8))
        rng=Random(612)
        incident=defaultdict(list)
        for c in sorted(Q):
            for t in c:incident[t].append(set(c)-{t})
        def greedy():
            S=set()
            for t in rng.sample(sorted(D),len(D)):
                w.charge('greedy',len(incident[t]))
                if not any(z<=S for z in incident[t]):S.add(t)
            return S
        for S in [L,N,set()]:print('corner',len(S),len(verify(A,S,C,D,w)))
        totals=Counter()
        for _ in range(128):
            S=greedy()
            assert verify(A,S,C,D,w)==S
            totals[len(S)]+=1
        print('maximal',sorted(totals.items())[:20])
        print('projection',json.dumps(sorted(Q)))
    finally:print('work',dict(w))
if __name__=='__main__':main()
