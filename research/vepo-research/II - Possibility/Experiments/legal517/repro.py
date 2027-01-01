from legal517 import *
rng=Random(517)
w=Work()
for n in range(2,9):
    V=set(range(1,n+1))
    for _ in range(60):
        C=set()
        for j in range(rng.randrange(20)):
            x,y,*rest=rng.sample(sorted(V),rng.randint(2,min(4,n)))
            C.add(tuple(sorted([-x,y]+[z*rng.choice([-1,1]) for z in rest])))
        C=sorted(C)
        try:rep,R=quotient(V,C,w)
        except ValueError:print(n,C);raise
        cubes=partition(set(rep.values()),R,w)
        masks=[x for x in range(1<<n) if all(any((x>>(abs(j)-1)&1)==(j>0) for j in row) for row in C)]
        assert bdd(rep,C,C,R)[0]==len(masks)==sum(1<<len(f) for y,f in cubes)
        for x in masks:
            chosen={j for j in V if (x>>(j-1))&1}
            on={rep[j] for j in chosen}
            assert physical(rep,on)==x and sum(y<=on<=y|f for y,f in cubes)==1
print('420 families',dict(w))
