from math import comb,log2
from functools import cache
steps=0
@cache
def choices(t,s):
    global steps
    steps+=1
    u=min(s,t//2)
    return sum(comb(s,i)*comb(t-s,i)*(1<<(t-s-i)) for i in range(min(u,t-s)+1))
for t in (3,4,5,6,8,10,20,44,100,200,400):
    vals=[(max(t-s,t-log2(choices(t,s))),s) for s in range(t+1)]
    price,s=min(vals)
    print(t,s,round(price,6),round(price/t,6))
assert steps<10000
print('choice counts',steps)
