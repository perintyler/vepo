from mixed335 import *
from random import Random
rng=Random(335)
n=0
for j in range(100):
    V=set(range(1,5+j%5))
    L={i:set(rng.sample(range(16),1+j%6))for i in V}
    P=groups(V,L)
    for m in range(1<<len(V)):
        X={i for i in V if (m>>(i-1))&1}
        mixed,a,b,peak=measure(P,X)
        assert peak<=(len(P)+mixed+14)//8 and peak<=2*((len(P)+7)//8)
        n+=1
print(n)
X,D,H,V,C,L=data()
rep,R=quotient(X,D,Work())
mask=int((Path(__file__).parent/'main.log').read_text().split()[-1],16)
assert mask==sum(1<<i for i in V if mask>>i&1)
target={i for i in X if mask>>rep[i]&1}
assert allowed(D,target)
assert measure(groups(X,H),target)==(139,145,145,38)
print("verified",len(target),len(D))
