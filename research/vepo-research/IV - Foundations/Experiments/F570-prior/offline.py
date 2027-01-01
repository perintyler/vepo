from itertools import product
from collections import Counter

units=65536*10+80000
assert units<=750000
tapes=list(product((3,28,224),repeat=2))
def worst(a,b):
    # Exact max over F566 windows at d=n.
    l=((b+1)&-(b+1)).bit_length()-1
    u=(255^a).bit_length()
    slack=max(a.bit_count(),b.bit_count())
    if l<u:
        slack=max(slack,u-l+(a&((1<<l)-1)).bit_count()+(b>>u).bit_count())
    return 8+slack
def score(a,b):
    first=a.bit_count()+b.bit_count()
    costs=[]
    for A,B in tapes:
        x=(a&A).bit_length()-1
        z=b&B
        y=(z&-z).bit_length()-1 if z else 8
        if x>=y:
            costs.append(first)
            continue
        free_a=(255^a)&((1<<y)-1)
        free_b=(255^b)&(256-(1<<(x+1)))
        hi=max(x+1,free_a.bit_length())
        lo=min(y,(free_b&-free_b).bit_length()-1 if free_b else 8)
        take_a=(255^a)&(256-(1<<lo))
        take_b=(255^b)&((1<<hi)-1)
        costs.append(first+take_a.bit_count()+take_b.bit_count())
    return costs
results=Counter()
best={}
for a,b in product(range(256),repeat=2):
    w=worst(a,b)
    costs=score(a,b)
    assert max(costs)<=w
    s=sum(costs)
    results[w,s]+=1
    if w not in best or s<best[w][0]:
        best[w]=(s,a,b,costs)
assert min(best)==11
for w,(s,a,b,costs) in sorted(best.items()):
    print("peak",w,"sum",s,"ties",results[w,s],"opening",a,b,costs)
for a,b in ((160,5),(224,7)):
    print("control",a,b,worst(a,b),sum(score(a,b)),score(a,b))
print("units",units)
