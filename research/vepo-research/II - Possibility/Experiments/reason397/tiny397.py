from reason397 import *
from random import Random
r=Random(397)
R=[(1,-2,3),(-1,2,4)]
I=index(R);w=Work()
assert learn(I,{1,2},set(),{1,2},{3,4},w)=={3,4}
assert all(valid({i for i,x in enumerate(s,1)if x=='1'},R)for s in ['0000','0010','0110','1110','1100'])
seen=0
for j in range(100):
    n=5+j%4;V=set(range(1,n+1));h={1,2,3}
    a=set();b=set(h)
    R=[(-1,2,4),(-2,3,4),(-3,1,4)]
    for _ in range(j%9):
        c=tuple(x*r.choice([-1,1])for x in r.sample(sorted(V),3))
        if valid(a,[c])and valid(b,[c]):R.append(c)
    g=learn(index(R),h,a,b,V-h,w)
    if g:
        for m in range(1<<n):
            X={i for i in V if m>>(i-1)&1}
            assert not valid(X,R)or X&h in [a,b]or bool(X&g)
            seen+=1
print('tiny',seen,w)
V,C,rep,R,L=data();W=Counter(rep.values());w=Work();z=Work()
for tag,a,b in dataset(rep):
    cost,G=infer(L,R,targets(),W,a,b,'learn',w)
    for g in G:
        f={x if x in a else -x for x in g}
        def contradiction(h):
            for s in product([-1,1],repeat=len(h)):
                seed={v*t for v,t in zip(sorted(h),s)}
                if seed&h not in [a&h,b&h] and units(R,seed|f,z)is not None:return False
            return True
        assert any(contradiction(h)for h in targets()if h<=a^b)
print('independent',z)
