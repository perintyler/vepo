from input import *
from cutrank import signatures,family
from progress import _bits
budget=2000000
covers=[]
for i,x in enumerate(d):
    lo=c=x^(1<<i)
    for j in _bits(lo):
        c&=~(d[j]^(1<<j))
    covers.append(c)
pairs=[]
for t in range(len(d)+1):
    first=(1<<t)-1
    states,calls=signatures(d,first,budget)
    budget-=calls
    naive,calls=family((c&first for c in covers[t:]),budget)
    budget-=calls
    pairs.append((len(states),len(naive)))
print(TIP,budget)
for j in range(2):
    q=max(x[j] for x in pairs)
    print(j,q,[t for t,x in enumerate(pairs) if x[j]==q],sum(x[j] for x in pairs))
print(pairs[len(d)//2],sum(u<v for u,v in pairs),sum(u>v for u,v in pairs))
