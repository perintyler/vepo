"""Enumerate integer partitions, check the decoder and probe exact precision."""
from itertools import count

if not __debug__:
    raise SystemExit("enable assertions")


def partitions(t,bound):
    if t==0:
        yield ()
    else:
        for a in range(1,min(t,bound)+1):
            for tail in partitions(t-a,a):
                yield (a,*tail)


def numerator(row,b):
    T=sum(row)
    return sum(T**b-(T-m)**b for m in row)


def recover(T,b,N):
    n=N//(T**b-(T-1)**b)
    rem=n*T**b-N
    result=[]
    for i in range(1,T):
        copies,rem=divmod(rem,(T-i)**b)
        result.extend([i]*copies)
    result.extend([T]*(n-len(result)))
    assert rem==0 and sum(result)==T
    return tuple(reversed(result))
checked=0
print("T,partitions,first_unique,first_all_later_unique,first_certified,explicit")
for T in range(1,31):
    rows=list(partitions(T,T))
    checked+=len(rows)
    floor=next(b for b in count(1) if (T//2+1)*(T-1)**b<T**b)
    explicit=T*(T//2+1).bit_length()
    assert floor<=explicit
    for row in rows:
        for b in (floor,explicit):
            assert recover(T,b,numerator(row,b))==row
    unique=[]
    for b in range(1,floor+1):
        unique.append(len({numerator(r,b) for r in rows})==len(rows))
    assert unique[-1]
    first=1+unique.index(True)
    steady=1+max((b for b,u in enumerate(unique,1) if not u),default=0)
    print(T,len(rows),first,steady,floor,explicit,sep=',')
assert checked<=50000
print("partitions",checked)
for p in (0,1,2,5,20,100,1000):
    b=4*(p+2)
    a,c=[numerator(r,b) for r in ((2,2),(3,1))]
    assert a!=c and a*(2**p)//(4**b)==c*(2**p)//(4**b)==2*2**p-1
print("truncation controls passed")


assert all((len({numerator(r,b) for r in partitions(8,8)})==22)==(b>=3 and b!=5)
           for b in range(51))
assert numerator((3,2,2,1),5)==numerator((4,1,1,1,1),5)==95588
print("eight-history reversal confirmed")

