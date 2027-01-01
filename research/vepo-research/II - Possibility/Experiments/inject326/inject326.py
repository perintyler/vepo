from mass320 import *
from item_family import segments,relation
from visit_route import REFS
from source import fetch
import sys
def streams(cache):
    ix=json.loads((Path(__file__).parent.parent/'obligations11'/'sources.json').read_bytes())
    D=[fetch(ix,cache,r)for r in REFS]
    w=Work()
    P,V,B=segments(*D,w)
    assert inputs()==(set(range(1,len(V)+1)),tuple(relation(*D,P,B,w)))
    print("pinned",len(P),len(V),w)
    return B
def rank(S,w):
    coeff=defaultdict(int)
    n=0
    for g,b in S:
        if g:
            assert b.endswith(b'\n')
            for line in b.split(b'\n')[:-1]:
                w.charge('rows',1)
                coeff[line]^=1<<n
            n+=1
    basis={}
    for a in coeff.values():
        while a:
            w.charge('pivot',1)
            i=a.bit_length()
            if i not in basis:
                basis[i]=a;break
            a^=basis[i]
    return n-len(basis)
def collide(S,w):
    rows=[];skip={};label={}
    assert len({abs(i)for i,b in S if i})==sum(i!=0 for i,b in S)
    for g,b in S:
        assert b.endswith(b'\n')
        i=len(rows)
        rows.extend(b.split(b'\n')[:-1])
        if g:skip[i]=len(rows);label[i]=g
    n=len(rows)
    start=(0,0,False)
    todo=[start];via={start:None}
    def push(q):
        w.charge('steps',1)
        if q not in via:
            w.charge('states',1)
            if len(via)>=500000:raise OverflowError('pairs')
            via[q]=curr;todo.append(q)
    while todo:
        curr=todo.pop()
        i,j,d=curr
        if d and i==j==n:
            A=set();B=set()
            while curr!=start:
                i,j,d=curr
                curr=via[curr];a,b,_=curr
                if i>a and j>b:
                    if a in label:A.add(label[a])
                    if b in label:B.add(label[b])
            def buf(Y):return b''.join(b for g,b in S if not g or g in Y)
            assert A!=B and buf(A)==buf(B)
            return sorted(A-B),sorted(B-A)
        if i in skip:push((skip[i],j,d))
        if j in skip:push((i,skip[j],d))
        if i<n and j<n and rows[i]==rows[j]:push((i+1,j+1,d or i!=j))
    return None
def study(B):
    w=Work();counts=Counter()
    for p,S in enumerate(B):
        gs=[g for g,b in S if g]
        if not gs:continue
        if len(gs)==2 and gs[0]==-gs[1]:
            assert len(S)==2 and S[0][1]!=S[1][1]
            counts['paired']+=1;continue
        d=rank(S,w)
        counts['paths']+=1;counts['nullity']+=d
        if d:
            counts['deficient']+=1
            pair=collide(S,w)
            print('inspect',p,len(gs),d,pair,flush=True)
            counts['collision']+=pair is not None
    print(counts,w)
if __name__=='__main__':study(streams(sys.argv[1]))
