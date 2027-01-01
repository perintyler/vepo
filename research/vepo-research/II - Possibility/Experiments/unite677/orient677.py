from probe677 import *
a,B=anchor()
m,M=cached()
V,f,d=inputs()
P,N,C,extra=predicates(a,B,m,M,Work())
G=P|N|C|f['A']
w=Work()
U=[2116,2143,2145,2146,2151]
for i in U[1:]:
    assert all(2116 in q for q in d['maps'].values() if i in scope(q))
    failed=[]
    for r in sorted(G):
        if i not in r:continue
        if simplify_units(sorted(G|{(-2116,)}|{(-t,) for t in r if t!=i}),w) is not None:failed.append(r)
    print('orient',i,failed)
    q=G|{(-j if j==i else j,) for j in U}
    z=model(V,sorted(q),(),[{j for j in V if a.x[j]}],w)
    obs=signed(d['maps'],labels(z,d['maps']))
    assert valid(z,q)
    assert all(simplify_units(sorted(G|obs|{(-j,)}),w) is None for j in U if j!=i)
print('work',dict(w))
