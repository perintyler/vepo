from itertools import combinations
count=0
def tick(n=1):
    global count
    assert count+n<=1500000
    count+=n
def words(a,b):
    for A in combinations(range(a+b),a):
        z=''.join('A' if j in A else 'B' for j in range(a+b))
        yield z,tuple(z[:j].count('A') for j in range(a+b+1))
def facts(z,x,w):
    labels=[(c,z[:i+1].count(c)) for i,c in enumerate(z)]
    return {(i,j) for i,j in enumerate(x)}|{(u,v) for j,u in enumerate(labels) for v in labels[j+1:j+1+w] if u[0]!=v[0]}
def allowed(x,w,F):
    n=len(x)-1
    if any(x[t+w]-x[t] in (0,w) for t in range(n+1-w)):return False
    def reached(u,t):
        c,k=u
        return (x[t] if c=='A' else t-x[t])>=k
    for u,v in F:
        if type(u)==int:
            if x[u]!=v:return False
        elif not (reached(u,u[1]+v[1]-1) and
             all(not reached(u,t) or reached(v,t+w) for t in range(1,n-w+1))):return False
    return True
def sweep(a,b,w):
    allwords=list(words(a,b))
    tick(len(allwords))
    legal={z:x for z,x in allwords if 'A'*w not in z and 'B'*w not in z}
    facts_by_z={z:facts(z,x,w) for z,x in legal.items()}
    gaps=0;median=0
    for p,q in combinations(legal,2):
        tick()
        F=facts_by_z[p]&facts_by_z[q]
        tick(len(allwords))
        Z={z:x for z,x in allwords if allowed(x,w,F)}
        assert set(Z)=={z for z,G in facts_by_z.items() if F<=G}
        for col in zip(*Z.values()):
            if len(set(col))!=max(col)-min(col)+1:gaps+=1
        for r in Z:
            tick()
            x=tuple(sorted(v)[1] for v in zip(Z[p],Z[q],Z[r]))
            assert x in Z.values()
            median+=1
    print(a,b,w,len(legal),gaps,median)
for a,b in [(2,2),(2,3),(3,3),(3,4)]:
    for w in range(2,a+b+1):sweep(a,b,w)
# Longer cases by direct opposing-corner transcripts.
for k in range(2,6):
    a=b=2*k;w=3*k-1
    F={(('A',1),('B',b)),(('B',1),('A',a))}
    Z=set()
    for z,x in words(a,b):
        tick()
        direct='A'*w not in z and 'B'*w not in z and 1<=z.rindex('B')-z.index('A')<=w and 1<=z.rindex('A')-z.index('B')<=w
        assert allowed(x,w,F)==direct
        if direct:Z.add(z)
    assert Z=={c*k+d*a+c*k for c,d in ['AB','BA']}
    print(k,w,sorted(Z))
print('units',count)
