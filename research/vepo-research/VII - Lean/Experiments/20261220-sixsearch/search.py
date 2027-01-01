from functools import cache
from itertools import combinations,product
from adaptive_spectrum_control import ready

def branches(n,pts,i):
    return tuple(tuple((x&((1<<i)-1))|((x>>(i+1))<<i) for x in pts if x>>i&1==b) for b in range(2))

@cache
def choices(n,pts):
    if n<=2 or not pts or ready([int(x in pts) for x in range(1<<n)]):
        return ((0,1),)
    pairs=set()
    for i in range(n):
        l,r=branches(n,pts,i)
        for (a,b),(c,d) in product(choices(n-1,l),choices(n-1,r)):
            pairs.add((1+max(a,c),b+d))
    return tuple(sorted((d,k) for d,k in pairs if not any(a<=d and b<=k and (a,b)!=(d,k) for a,b in pairs)))

if __name__=="__main__":
    for n in range(1,5):
        for j,t in enumerate(combinations(range(1,64),n-1)):
            pts=(0,)+t
            f=choices(6,pts)
            if len(f)>1:
                print(n,j,pts,f)
                raise SystemExit
        print(n,j+1,'none',flush=True)
