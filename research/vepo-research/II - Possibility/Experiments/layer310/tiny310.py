from layer310 import *
rng=Random(310)
w=Work()
for j in range(50):
    m=2+j%5
    path={i:(i-1)//2 for i in range(1,2*m+1)}
    C=set()
    for _ in range(j%11):
        x,y,z=rng.sample(list(path),3)
        C.add(tuple(sorted(rng.choice([(-x,y),(-x,-y,z),(-x,y,z)]))))
    G=propagate(path,C,w)
    F=Ports(path,G,C,w)
    for T in range(1<<m):assert peak(F,T,w)==F.eval(T)==direct(path,G,C,T,w)
print(w)
