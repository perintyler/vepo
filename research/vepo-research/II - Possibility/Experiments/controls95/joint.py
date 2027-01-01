from ctrl import *
from simul import joint
d,g,r,p,H,E,F=load()
collect,dp=joint(d)
w=Counter()
C=[15,23,77,95]
def restrict(v,k,one):
    if v<=1:return v
    j,l,h=d.node[v]
    if j in C:return restrict(h if k>>C.index(j)&1 else l,k,one)
    if j==79 and one:return restrict(h,k,one)
    return d.mk(j,restrict(l,k,one),restrict(h,k,one))
restrict=cache(restrict)
for i,k,f in [(244,8,[10,62]),(244,10,[10,62]),(634,8,[10,62]),(2206,8,[10,62]),(2832,0,[10,62,79,86])]:
    for norm in [False,True] if 79 in f else [False]:
        z={b:restrict(v,k,norm) for b,v in p[i].items()}
        masks=collect(z,sum(bit(j) for j in f if not norm or j!=79))
        big=max(masks,key=int.bit_count)
        print(i,k,norm,labels(big),labels(masks[big]),len(masks),dp.cache_info().currsize)
