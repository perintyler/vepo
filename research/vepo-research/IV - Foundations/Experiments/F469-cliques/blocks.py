from itertools import permutations
from collections import Counter
units=0
def charge():
    global units
    assert units<250000
    units+=1
t=[tuple(map(int,g)) for g in '012 012 013 234 345 467 567 567'.split()]
def layout(ts,rows):
    i=len(rows)
    if i==4:return rows
    for p in permutations(ts[i]):
        charge()
        if all(p[j]!=rows[j][i-1] for j in range(i)):
            r=layout(ts,rows+[p])
            if r:return r
print('K4 schedules',layout(t[:4],[]),layout(t[4:],[]))
for n in range(8,30,3):
    for start in range(0,n-7,3):
        def regular(a,b):return [(i,i+1,i+2) for i in range(a,b,3) for _ in range(3)]
        ts=regular(0,start)+[tuple(start+x for x in row) for row in t]+regular(start+8,n)
        local=Counter()
        cost=excess=0
        for i in range(n):
            for j in [*range(i+1,n+1),n]:
                charge()
                mixed=[0<sum(i<=x<j for x in g)<3 for g in ts]
                v=''.join(chr(k+65) for k,b in enumerate(mixed[start:start+8]) if b)
                if sum(mixed)==len(v):local[v]+=1
                saved=(sum(mixed)-len(v))//3+sum(sum(mixed[x:x+4])>=3 for x in (start,start+4))
                cost+=2*sum(mixed)-saved
                excess+=sum(mixed)//3-saved
        assert cost==(10*n*n+21*n-37)//3+5 and excess==3
        assert min(local['ABC'],local['FGH'])>=3
        assert min(local[x] for x in ('CDE','DEF','ABD','EGH','CDEF'))>=1
    print(n,cost)
print('charged incl replay',2*units)
