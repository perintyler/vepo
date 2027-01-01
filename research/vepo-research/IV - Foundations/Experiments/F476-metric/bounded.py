from itertools import combinations
from collections import Counter
units=0
def charge(n=1):
    global units
    assert units+n<=370000
    units+=n

def layout(n,i,k,move):
    u=n if n%3==0 else n-(3+n%3)
    a=(i-1)//3*3+1
    b=min((k-1)//3*3+1,u-2)
    move=move and a<b
    rows=[]
    for g in range(1,u+1,3):
        if move and a<=g<b:
            rows.append([g,g+1,g+2])
            for _ in range(2):
                rows.append([a if g==a and x==i else x for x in (g+1,g+2,g+3)])
        else:rows.extend([[g,g+1,g+2] for _ in range(3)])
    if u<n:
        rows.extend([[u+1+(g+j)%(n-u) for j in range(3)] for g in range(n-u)])
    if move:
        assert sum(i in r for r in rows)==1
        for r in rows[(b-1):(b+1)]:
            assert r[0]==b
            r[0]=i
        targets=(b-1,b)
    else:targets=tuple(x for x,r in enumerate(rows) if i in r)[:2]
    assert len(rows)==n and all(len(set(r))==3 for r in rows)
    assert Counter(sum(rows,[]))=={e:3 for e in range(1,n+1)}
    return rows,targets
worst=0
for n in range(3,29):
    N=n+2
    wins=[(a,b) for a,b in combinations(range(N),2)]
    M={t:sum(1<<l for l,(a,b) in enumerate(wins) if a<t<=b) for t in range(1,N)}
    charge(len(wins))
    for i in range(1,n+1):
        for k in range(i,n+1):
            j=k+1
            H=M[i]|M[j]
            nearest=(j-i)*min(i,N-j)
            charge(n+1)
            assert min((H^v).bit_count() for v in M.values())==nearest
            results=[]
            for move in (False,True):
                charge(n)
                ts,which=layout(n,i,k,move)
                mass=0
                for z,r in enumerate(ts):
                    a,b,c=(H if t==i and z in which else M[t+(t>k)] for t in r)
                    w=((a|b|c)^(a&b&c)).bit_count()
                    assert 2*w==(a^b).bit_count()+(a^c).bit_count()+(b^c).bit_count()
                    assert w>=(nearest if z in which else 2*N-3)
                    mass+=w
                results.append(mass)
            lower=(n-2)*(2*N-3)+2*nearest
            gap=min(results)-lower
            assert 0<=gap<=100*n
            worst=max(worst,gap/n)
            if n%12==0 and i==n//4+1 and k==n//2+1:
                print(n,lower,results,'gain',results[0]-results[1])
print('max gap over n',worst)
print('charged incl replay',2*units)
