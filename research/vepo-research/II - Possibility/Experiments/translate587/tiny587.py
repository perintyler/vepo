from trans587 import *
g=Random(587)
w=Work()
for t in range(200):
    n=4
    A={j:g.choice([True,False]) for j in range(1,8)}
    O={j:j%2 for j in range(1,5)}
    select=[[{j for j in O if O[j]==k and g.randrange(2)} for _ in range(2)] for k in range(2)]
    block=[g.randrange(16) for _ in range(2)]
    allow=[[15^b,15] for b in block]
    change={j:g.randrange(16) for j in range(5,8)}
    C=[tuple(j*g.choice([1,-1]) for j in g.sample(range(1,8),g.randint(1,5))) for _ in range(8)]
    def ok(c,s,b):
        y={j:A[j]^(j in select[O[j]][(b>>O[j]&1)|int(bool(s&block[O[j]]))] if j in O else bool(change[j]&s)) for j in A}
        return satisfies(c,y)
    K=[c for c in C if all(ok(c,0,b) for b in range(4))]
    L=conditions(K,A,O,select,change,allow,n,w)
    good={s:all(ok(c,s,b) for c in K for b in range(4)) for s in range(16)}
    for S in range(16):
        assert fails(L,S,w)==any(not good[s] for s in range(16) if s&S==s)
print('oracle',3200,dict(w))
