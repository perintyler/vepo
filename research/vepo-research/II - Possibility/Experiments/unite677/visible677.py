from probe677 import *
a,B=anchor()
m,M=cached()
V,f,d=inputs()
w=Work()
P,N,C,extra=predicates(a,B,m,M,w)
G=P|N|C|f['A']
seed=[{i for i in V if a.x[i]}]
for i in [2143,2145,2146,2151]:
    z=model(V,sorted(G|{(2116,)}),(-i,),seed,w)
    if z is None:
        print("impossible",i);continue
    obs=labels(z,d['maps'])
    assert valid(z,G) and z[2116] and z[i]
    assert compare(a,z,G,w)[-1]
    assert simplify_units(sorted(G|{(-i,)}|signed(d["maps"],obs)),w) is None
    print("visible",i,sum(v!=z[j] for j,v in a.x.items()),len(obs))
    seed.append({j for j in z if z[j]})
print("cost",dict(w))
