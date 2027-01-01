from itertools import product
ops=0
for m in range(1,32):
    assert ops+(m+1)**2<=16000
    ops+=(m+1)**2
    grid=set(product(range(m+1),repeat=2))
    cover=set()
    for i in range(m+1):
        history=[(x,0) for x in range(i)]+[(i,y) for y in range(m+1)]+[(x,m) for x in range(i+1,m+1)]
        assert len(history)==2*m+1
        cover.update(history)
        for j in range(m+1):
            pre=[(0,i),(1,j)]
            need=[(c,u-1) for c,u in pre if u]
            omit=[(c,u) for c,u in pre if u<m]
            assert len(need)+len(omit)<=4
            assert [v for v in grid if all(v[c]>x for c,x in need) and all(v[c]<=x for c,x in omit)]==[(i,j)]
    assert cover==grid and sum(x+y==m for x,y in grid)==m+1
print('exact grid',ops)
