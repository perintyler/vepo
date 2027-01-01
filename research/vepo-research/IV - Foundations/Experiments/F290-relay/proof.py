from collections import Counter
names='ABCMDFG'
P,R,S,T,U,Q=('ABCMDGF','CABMDGF','MABCDGF','DABCMGF','FABCM DG'.replace(' ',''),'GABCMDF')
tail='CMDFG'
w=14
cost=0
def tick(n):
    global cost
    assert cost+n<=250000
    cost+=n
def encode(seq):
    counts=Counter()
    out=[]
    cuts=[(0,)*len(names)]
    for c in seq:
        counts[c]+=1
        out.append((c,counts[c]))
        cuts.append(tuple(counts[x] for x in names))
    return out,cuts
def order(k,j):
    assert 4<=j<=k+3
    blocks=[P]*(j-3)+[R,S,T,U]+[Q]*(k+6-j)
    assert len(blocks)==k+7
    return ''.join(b+tail for b in blocks)
def audit(k):
    n=k+7
    ref,at=encode(order(k,4))
    edges=[]
    for i in range(n-1):
        for a,b in ('AB','BA','AC','BC','CM','MD','DF'):
            x=(a,i*(1+(a in tail))+1)
            y=(b,(i+1)*(1+(b in tail))+1)
            edges.append((x,y))
    # Fixed negative transcript via injection.
    neg=set()
    for x,y in edges:
        cut=list(at[ref.index(x)])
        cut[names.index(y[0])]=y[1]
        neg.add(tuple(cut))
    assert len(neg)==len(edges)
    baseline=''.join(b+tail for b in [P]*(n-2)+[Q,Q])
    _,pins=encode(baseline)
    obs={12*i+r for i in range(n) for r in (6,7,12)}
    obs.update(range(1,8))
    obs.update(range(12*(n-2)+1,12*(n-2)+8))
    variable={12*j+6 for j in range(4,k+4)}
    assert not neg&{pins[r] for r in obs} or k==1
    for j in range(4,k+4):
        z=order(k,j)
        tick(2*len(z)+len(edges)+len(obs))
        assert all(len(set(z[t:t+w]))==7 for t in range(len(z)-w+1))
        labels,cuts=encode(z)
        pos={v:t for t,v in enumerate(labels)}
        assert all(1<=pos[y]-pos[x]<=w for x,y in edges)
        assert {r for r in obs if cuts[r]!=pins[r]}=={12*j+6}
        assert not neg&set(cuts)
    print(k,12*n,len(edges),len(obs-variable),cost,flush=True)
for k in (1,2,3,6,11,21,37):audit(k)
