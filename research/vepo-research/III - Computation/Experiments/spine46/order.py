from itertools import permutations
from collections import Counter
import sys
left=120000
def pay(n):
    global left
    if n>left:raise RuntimeError
    left-=n

def count(m,order=None):
    pairs=[(2*i+1,2*i+2) for i in range(m)]
    counts=[0,0]
    def go(path):
        pay(2+2*m)
        s=path.get(0,0)
        counts[s]+=1
        fixed=[0]
        for pair in pairs:
            a,b=pair[::1-2*s]
            fixed.append(a)
            if not path.get(a,0):fixed.append(b)
        for i in (fixed if order is None else order):
            if i in path or i not in fixed:continue
            go({**path,i:1})
            path[i]=0
    go({})
    return tuple(counts)
print(sys.version)
for m in (1,2):
    hist=Counter()
    print('online',m,count(m))
    for p in permutations(range(2*m+1)):
        pay(1)
        a,b=count(m,p)
        e=sum(p.index(2*i+2)<p.index(2*i+1) for i in range(m))
        hist[a+b]+=1
        if a<3**(m-e)*4**e or b<3**e*4**(m-e):
            print('bad',m,p,a,b,e)
            raise AssertionError
    print('all orders',m,sorted(hist.items()))
print('charges',120000-left)

