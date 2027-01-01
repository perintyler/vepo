from collections import Counter
from itertools import product
units=0
def charge():
    global units
    assert units<750000
    units+=1

for n in range(7,38,3):
    expected=n*(2*n+1)+2*(n-2)
    optimum=(5*expected+n)//3+4
    stats=Counter()
    for i,j in product(range(0,n-3,3),repeat=2):
        charge()
        ts=[(i,i+1,i+3),(j,j+2,j+3)]
        d=Counter(a for t in ts for a in t)
        for a in range(n):
            charge()
            m=3-d[a]
            if m<0 or (m and a>n-3): break
            for _ in range(m):
                t=(a,a+1,a+2)
                ts.append(t)
                d.update(t)
        else:
            assert i<=j and len(ts)==n and set(d.values())=={3}
            h=[sum(u<c<=w for u,v,w in ts) for c in range(n+1)]
            if i<j:assert [c for c,x in enumerate(h) if x%3]==list(range(i+3,j+2))
            mass=loss=questions=0
            for a in range(n):
                for b in [*range(a+1,n+1),n]:
                    charge()
                    m=sum(0<sum(a<=x<b for x in t)<3 for t in ts)
                    if b-a>=3:assert m==h[a]+h[b]
                    mass+=m
                    loss+=m%3
                    questions+=(5*m+2)//3
            assert mass==expected and loss>=n and (loss==n)==(i==j)
            assert (questions+4==optimum)==(i==j)
            stats[i==j]+=1
            continue
        assert i>j
    k=(n-1)//3
    assert stats==Counter({True:k,False:k*(k-1)//2})
    print(n,expected,optimum,stats[True],stats[False])
print('charged incl replay',2*units)
