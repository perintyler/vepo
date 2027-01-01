from itertools import product, combinations
from collections import defaultdict
count=0
def tick(n=1):
    global count
    assert count+n<=500000
    count+=n
def check(n,w):
    data=defaultdict(list)
    for z in product(range(3),repeat=n):
        tick()
        if all(len(set(z[t:t+w]))==3 for t in range(n-w+1)):
            a,b,c=(z.count(i) for i in range(3))
            if a>=b>=c>0:data[(a,b,c)].append(z)
    tested=0;res=None
    for shape,words in data.items():
        masks=defaultdict(int)
        for j,z in enumerate(words):
            for t in range(1,n):
                masks[tuple(z[:t].count(i) for i in range(3))]|=1<<j
        for u,v,r in combinations(masks,3):
            tick()
            tested+=1
            x,y,z=(masks[p] for p in (u,v,r))
            if x&y and y&z and x&z and not x&y&z:
                res=shape,sorted([u,v,r],key=sum),[''.join('ABC'[i] for i in words[m.bit_length()-1]) for m in [x&y,y&z,x&z]]
                break
        if res:break
    print(n,w,tested,count,res,flush=True)
    return res
for n in range(4,10):
    if any(check(n,w) for w in range(4,min(7,n))):break
check(6,3)
check(6,6)
