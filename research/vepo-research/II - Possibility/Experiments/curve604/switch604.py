from curve604 import *
p,D,dag,s,X=setup()
w=Work()
W=[22750 if j==1601 else 46200 if j==1431 else 1 for j in D]
starts,H=curve(s,W,w)
print('pieces',len(H))
for i in range(1,len(H)):
    x=H[i][2]&~H[i-1][2]
    if x:
        print('switch',i,float(starts[i]*10/p.a.total),[D[k] for k in bits(x)],[D[k] for k in bits(H[i-1][2]&~H[i][2])][:25])
for r in [Fraction(3,4),Fraction(5,4),Fraction(3)]:
    t=r*p.a.total/10
    c,m,z,a,b=check(p,D,dag,X,s,W,t,w)
    print('sample',float(r),c,[j for j in [1601,1431] if not z>>D.index(j)&1],len(D)-z.bit_count(),(a+s.base)/p.a.total)
    assert not m
rng=Random(604)
hist=Counter()
for _ in range(30):
    W=[rng.randint(1,12)*p.chunks[j][4] for j in D]
    k=Work()
    starts,H=curve(s,W,k)
    w.charge('random',k['merged'])
    hist[sum(bool(y[2]&~x[2]&~(x[3]|y[3])) for x,y in zip(H,H[1:]))]+=1
print('random',hist,dict(w))
