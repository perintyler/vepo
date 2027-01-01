from probe677 import *
a,B=anchor()
m,M=cached()
V,f,d=inputs()
P,N,C,extra=predicates(a,B,m,M,Work())
G=P|N|C|f['A']
w=Work()
U=[2116,2143,2145,2146,2151]
seed=[{i for i in V if a.x[i]}]
out=[]
for size in range(6):
    from itertools import combinations
    for zero in combinations(U,size):
        q=G|{(-i if i in zero else i,) for i in U}
        z=model(V,sorted(q),(),seed,w)
        if z is None:continue
        assert valid(z,q) and compare(a,z,G,w)[-1]
        seed.append({j for j in z if z[j]})
        out.append(frozenset(zero))
print("patterns",len(out),[sorted(s) for s in simplify(out,w)])
for size in range(1,6):
    covers=[S for S in combinations(U,size) if all(not s.isdisjoint(S) for s in out)]
    if covers:print("min",covers);break
print("cost",dict(w))
