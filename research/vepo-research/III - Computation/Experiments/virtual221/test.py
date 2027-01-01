from fractions import Fraction as Q
import sys,itertools,math
print(sys.version)
g=Q(3,5)
L=Q(4472,10000)
assert L**2<Q(1,5)<g**2
U=Q(4,15)
assert Q(1,4)+Q(1,5)/12==U==Q(1,3)-(1+Q(1,5))/18
assert Q(1,4)+g*g/12-L*(2-3*g*g+g**3)/24<U
assert Q(1,4)+g*g/12-L*(1-g*g)/12<U
assert Q(1,4)+(g-L)*g**3/12<U
print('bound',U)
# Scan a queue of pre-x external A/B witnesses. Best possible chance of hiding d assumes
# each witness can assign d directly upon arrival. Additional spurious tags only hasten payment.
c=math.sqrt(.2)
N=24
ops=0
for n in range(4):
    count=miss=revisit=0
    for q in itertools.product(range(N),repeat=n+1):
        d,*w=[(i+.5)/N for i in q]
        for spurious in ([],[.25],[.7,.8]):
            ops+=1
            k=min(w,default=2)
            early=d<=k
            forced=d<=c
            initial=sum(t<=d for t in w+spurious)>=2 and d<=float(g)
            late=len(w+spurious)>=2 and d<=float(g)
            actual=early or forced or initial or late
            if len(w)>=2 and d<=float(g):assert actual
            if len(w)<=1 and d<=max(c,k):assert actual
            if late and not (early or forced or initial):revisit+=1
            if not spurious:
                count+=1
                miss+=not actual
    print(n,miss,count,revisit)
    assert miss/count<=.4+2/N
    if n>=2:assert revisit
print('minimum one witness')
# exactly one external witness e other than target and d. e must be <= x.
for N in [4,16,64,256,1024]:
    area=sum(d<=c*N or d<=e for d in (k+.5 for k in range(N)) for e in (j+.5 for j in range(N)))/N**2
    ops+=N**2
    print(N,area)
    assert abs(area-.6)<=2/N
assert ops<3000000
print(ops)
