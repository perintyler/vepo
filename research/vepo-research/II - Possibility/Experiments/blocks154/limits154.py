from quot import *
for m in [3,4,5,6]:
    n=(1<<m)-1
    U=(1<<n)-1
    rows=[(sum(1<<(i-1) for i in range(1,n+1) if i>>j&1),j+1) for j in range(m)]
    assert len(classify(U,rows,rows))==n
    w=Counter()
    g=Bridge(U,rows,rows,w)
    p=g.peak()
    ans=p,g.solve(p)[0]
    if n<=16:assert ans==solve(U,rows,rows,Counter())
    print(m,n,ans,dict(w))
def ties(A,B,n):
    U=(1<<n)-1
    groups=classify(U,A,B)
    best=solve(U,A,B,Counter())
    count=contiguous=0
    for p in permutations(bits(U)):
        c=[score(x,A,B) for x in accumulate(p,or_,initial=0)]
        if (max(c),sum(c))==best:
            count+=1
            contiguous+=all(max(p.index(j) for j in bits(g))-min(p.index(j) for j in bits(g))==g.bit_count()-1 for g in groups)
    return best,count,contiguous
# Distinct incidence vectors from a common global support plus a zero-cost singleton pair.
print('ties',ties([(7,1),(1,1)],[(7,1),(1,1)],3))
print('star',ties([(3,1),(5,1)],[(3,1),(5,1)],3))
