from itertools import combinations
from functools import cache
from collections import Counter
names='ABCMDFG'
tail='CMDFG'
P,R,S,T,U,Q='ABCMDGF','CABMDGF','MABCDGF','DABCMGF','FABCDMG','GABCMDF'
cost=0
def tick(n=1):
    global cost
    assert cost+n<=1600000
    cost+=n
def path(z):
    x=[0]*7
    pins=[tuple(x)]
    labels=[]
    for c in z:
        i=names.index(c)
        x[i]+=1
        labels.append((i,x[i]))
        pins.append(tuple(x))
    return pins,labels
def add(x,y):return tuple(a+b for a,b in zip(x,y))
@cache
def gadget(k):
    assert k>=2
    n=k+7
    base,_=path(''.join(c+tail for c in [P]*(n-2)+[Q,Q]))
    fixed={base[12*i+t] for i in range(n) for t in (6,7,12)}
    fixed.update(base[1:8])
    fixed.update(base[-24:-17])
    # The penultimate permutation occupies the seven cuts after rank 12*(n-2).
    fixed.update(base[12*(n-2)+1:12*(n-2)+8])
    opt=tuple(base[12*j+6] for j in range(4,k+4))
    fixed.difference_update(opt)
    seq=[]
    neg={}
    for j in range(4,k+4):
        blocks=[P]*(j-3)+[R,S,T,U]+[Q]*(k+6-j)
        z=''.join(c+tail for c in blocks)
        seq.append(z)
        pins,labels=path(z)
        pos={x:i for i,x in enumerate(labels)}
        if not neg:
            for i in range(n-1):
                for u,v in ('AB','BA','AC','BC','CM','MD','DF'):
                    x=(names.index(u),i*(1+(u in tail))+1)
                    y=(names.index(v),(i+1)*(1+(v in tail))+1)
                    cut=list(pins[pos[x]])
                    cut[y[0]]=y[1]
                    assert tuple(cut) not in neg
                    neg[tuple(cut)]=(x,y)
        tick(len(z)+len(neg)+len(fixed))
        assert all(len(set(z[t:t+14]))==7 for t in range(len(z)-13))
        assert fixed<=set(pins)
        assert set(opt)-set(pins)=={opt[j-4]}
        assert not set(neg)&set(pins)
        for p,(x,y) in neg.items():
            assert p[x[0]]<x[1] and p[y[0]]>=y[1] and 1<=pos[y]-pos[x]<=14
    return base[-1],fixed,opt,neg,seq
def compile_case(n,clauses):
    # Each clause is a tuple of masks. It forbids hitting every mask.
    segments=[]
    zero=(0,)*7
    fixed=set()
    neg={}
    rows=[set() for i in range(n)]
    origin=zero
    for G in list(clauses)+[(1<<i,0) for i in range(n)]:
        totals,always,opt,diag,seq=gadget(max(2,len(G)))
        for p in always:fixed.add(add(p,origin))
        if len(G)==1:fixed.add(add(opt[1],origin))
        for mask,p in zip(G,opt):
            for i in range(n):
                if mask>>i&1:rows[i].add(add(p,origin))
        for q,pair in diag.items():
            key=add(q,origin)
            assert key not in neg
            neg[key]=tuple((i,j+origin[i]) for i,j in pair)
        segments.append((tuple(add(p,origin) for p in opt),seq))
        origin=add(totals,origin)
    assert len(set(map(frozenset,rows)))==n and all(rows)
    assert not set(neg)&set.union(fixed,*rows)
    def witness(x):
        tick(1+len(segments))
        wanted=set.union(fixed,*(row for i,row in enumerate(rows) if x>>i&1))
        words=[]
        for pins,seq in segments:
            j=next((j for j,p in enumerate(pins) if p not in wanted),None)
            if j is None:return
            words.append(seq[j])
        return ''.join(words)
    # Explicit full replay on one maximal accepted coalition per case.
    good=0
    for i in range(n):
        if witness(good|1<<i):good|=1<<i
    z=witness(good)
    pins,labels=path(z)
    pos={v:i for i,v in enumerate(labels)}
    tick(len(z)+len(neg)+len(fixed))
    assert pins[-1]==origin and all(len(set(z[t:t+14]))==7 for t in range(len(z)-13))
    assert fixed<=set(pins) and all(rows[i]<=set(pins) for i in range(n) if good>>i&1)
    for p,(x,y) in neg.items():
        assert p[x[0]]<x[1] and p[y[0]]>=y[1] and 1<=pos[y]-pos[x]<=14
    return witness
def clutters(first,H):
    yield H
    for x in range(first,16):
        tick()
        if all(x&y not in (x,y) for y in H):
            yield from clutters(x+1,H+(x,))
n=total=0
for H in clutters(1,()):
    W=compile_case(4,[tuple(1<<i for i in range(4) if edge>>i&1) for edge in H])
    for mask in range(16):
        assert bool(W(mask))==all(mask&e!=e for e in H)
        total+=1
    n+=1
print('clutters',n,total,cost,flush=True)
assert n==167
for k in (2,3,5,7):
    G=tuple(3<<(2*i) for i in range(k))
    W=compile_case(2*k,[G])
    count=0
    for mask in range(1<<(2*k)):
        assert bool(W(mask))==any(not mask&g for g in G)
        count+=all((mask&g).bit_count()==1 for g in G)
    assert count==2**k
    print('product',k,count,cost,flush=True)
z=Q+tail
y=P+tail
print('gaps',[12-z.rindex(c)+y.index(c) for c in names])
