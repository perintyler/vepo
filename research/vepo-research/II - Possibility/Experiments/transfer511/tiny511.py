from selector511 import *
from itertools import product
rng=random.Random(511)
w,u,a=Work(),Work(),Work()
univ=list(map(bytes,product(b'abc',repeat=3)))
cases=0
for _ in range(300):
    keys=rng.sample(univ,7)
    pairs=[tuple({k for k in keys if rng.randrange(4)==0} for q in range(2)) for i in range(4)]
    v={s:Counter({0:8,**{1<<i:rng.randrange(-2,3) for i in range(4)}}) for s in rng.sample(univ,10)}
    T,M,menus=family(pairs,set(),{3:{s:sum(v[s].values()) for s in list(v)[:6] if sum(v[s].values())}},w)
    if not T:continue
    t,m,menu=T[3],M[3],menus[3]
    F={j:evalterms(t,m,v,j,u,4) for j in menu}
    extra,s=mean(m,menu,F,a)
    leaves=list(winners(m,menu,a))
    total=0
    for x in range(16):
        d=t.encode(assemble(pairs,set(),x))
        scores=t.direct(d)
        j=min(menu,key=lambda k:scores[k])
        assert [i for i,mask,on in leaves if mask&x==on]==[j]
        for word,row in v.items():
            found,n=t.lookup(d,j,word)
            assert found==bool(d&t.index.get(word,0))
            total+=n*sum(c for i,c in row.items() if not i or i&x)
        cases+=1
    assert mandatory(m,t,v)+extra/32==Fraction(total,16)
print(cases,dict(a))
