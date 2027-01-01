from functools import cache
from itertools import product
@cache
def frontier(t):
    if min(t)==max(t):return ((0,1),)
    pairs=set()
    for i in range((len(t)-1).bit_length()):
        l,r=(tuple(v for x,v in enumerate(t) if x>>i&1==b) for b in range(2))
        for (a,b),(c,d) in product(frontier(l),frontier(r)):
            pairs.add((1+max(a,c),b+d))
    return tuple(sorted((d,k) for d,k in pairs if not any(a<=d and b<=k and (a,b)!=(d,k) for a,b in pairs)))

if __name__=="__main__":
    for m in range(5):
        count=0
        first=None
        for n in range(1<<(1<<m)):
            t=tuple(n>>j&1 for j in range(1<<m))
            f=frontier(t)
            if len(f)>1:
                count+=1
                if first is None:first=(n,t,f)
        print(m,count,first)

