from engine194 import *
t,p,rr=next(inputs())
s=inverse(p)
up,lo,o=orders(p,s)
groups={}
for i in o:groups.setdefault((p[i],s[i]),[]).append(i)
def fmt(m):return [j.bit_length() for j in bits(m)]
for (r,z),c in groups.items():
    print([j.bit_length() for j in c],fmt(lo[c[0]]),len(fmt(up[c[0]])),len(fmt(r)),len(fmt(z)))
for order in (o,o[::-1]):
    d=DD(order)
    try:
        H=d.direct(up,lo)
        print('direct',d.entries,len(d.edges))
        for r in (max(s.values(),key=int.bit_count),max(p.values(),key=int.bit_count)):
            b=next(b for b in p if r in (p[b],s[b]))
            H=d.step(H,r|b,r==p[b])
            print('step',d.entries,len(d.edges))
    except OverflowError as e:print(e,d.entries,len(d.edges))
