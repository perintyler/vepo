from itertools import product
from random import Random
from menus import codebook,dual,hull,recover,reply,signal,spread,transpose
rng=Random(268)
count=points=checks=0
for m,n in ((2,2),(2,3),(3,3)):
    data=product(range(3),repeat=m*n) if m<3 else (rng.choices(range(3),k=9) for _ in range(50))
    for z in data:
        c=tuple(tuple(z[i*n:i*n+n]) for i in range(m))
        t=transpose(c)
        count+=1
        for mat,rev in ((c,t),(t,c)):
            # All row offsets with minimum 0 and maximum 2 suffice since entries lie in [0,2].
            def prices(length):
                return [p for p in product(range(3),repeat=length) if min(p)==0]
            witness={}
            for a in prices(len(mat)):
                v=[min(x+y for x,y in zip(col,a)) for col in rev]
                witness[tuple(x-v[0] for x in v)]=a
            vs=hull(mat)
            assert len(vs)==len(witness) and set(vs)==set(witness)
            points+=len(vs)
            ds=[dual(mat,v) for v in vs]
            assert set(ds)==set(hull(rev))
            assert all(spread(x,y)==spread(u,v) for x,u in zip(vs,ds) for y,v in zip(vs,ds))
            book,clique=codebook(vs)
            assert all(spread(x,y)>=2 for x in clique for y in clique if x!=y)
            assert all(book[x]!=book[y] or spread(x,y)<=1 for x in vs for y in vs)
            for v,a in witness.items():
                for b in prices(len(rev)):
                    checks+=1
                    assert checks<=2000000
                    j=reply(book,book[v],b)
                    i=recover(mat,a,j)
                    assert a[i]+mat[i][j]+b[j]==min(x+y+mat[r][s] for r,x in enumerate(a) for s,y in enumerate(b))
print(count,points,checks)
