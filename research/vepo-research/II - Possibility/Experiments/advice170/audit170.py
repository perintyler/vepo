from advice170 import *
def brute(n,R):
    P=Counter()
    Q=Counter()
    for m in range(1<<n):
        a=b=0
        for j,(c,x,y) in enumerate(R):
            a|=int(bool(x&m and not y&m))<<j
            b|=int(bool(y&m and not x&m))<<j
        P[a,b]+=1
    for q in permutations(bits((1<<n)-1)):
        a=b=0
        for j,(c,x,y) in enumerate(R):
            i=next(i for i in q if i&(x|y))
            a|=int(bool(i&x and not i&y))<<j
            b|=int(bool(i&y and not i&x))<<j
        Q[a,b]+=Fraction(1,factorial(n))
    w=Work()
    assert P==batch(n,R,w) and Q==orders(n,R,w)
    return factorial(n)
rng=Random(17001)
count=0
for i in range(42):
    n=1+i%7
    R=equiv([(1,rng.randrange(1<<n),rng.randrange(1<<n)) for _ in range(4)])
    count+=brute(n,R)
print('orders',count)
for b in range(1,5):
    R=[(1,1,2<<j) for j in range(b)]
    w=Work()
    assert len(menu(R,batch(b+1,R,w),w))==2
    assert len(menu(R,orders(b+1,R,w),w))==1<<b
    brute(b+1,R)
for t,n,paths,rows in graphs():
    R=equiv(rows)
    for a,b,q in sorted(risk(n,R,batch(n,R,Work())))[:2]:
        print(t,a,float(b),q)
    print(t,'min mean',float(min(z[1] for z in risk(n,R,batch(n,R,Work())))))
