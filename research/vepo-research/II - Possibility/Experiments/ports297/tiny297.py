from ports297 import *
rng=Random(297)
w=Work()
improved=total=0
for case in range(64):
    m=2+case%5
    path={i:(i-1)//2 for i in range(1,2*m+1)}
    C=set()
    for _ in range(0 if case%8==0 else 2*m):
        x,y=rng.sample(range(m),2)
        a,b=[rng.sample([2*p+1,2*p+2],rng.randint(1,2))for p in (x,y)]
        C.add(tuple(sorted([-i for i in a]+b)))
    G=propagate(path,C,w)
    f=Ports(path,G,C,w)
    for T in range(1<<m):
        v=f.eval(T)
        assert v==direct(path,G,C,T,w)
        improved+=int(v>full(path,G,T)[0])
        total+=1
print("checks",total,improved,w)
