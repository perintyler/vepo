from itertools import product
used=0
for n in range(1,10):
    assert used+3**n+2**n<=50000
    used+=3**n+2**n
    counts={}
    for symbols in product((-1,0,1),repeat=n):
        key=tuple(x!=-1 for x in symbols)
        win=True
        for i,x in enumerate(symbols):
            l=symbols[i-1] if i else -1
            r=symbols[i+1] if i+1<n else -1
            if i%2==0: l,r=r,l
            guess=l if l!=-1 else max(0,r)
            if x!=-1 and guess!=x:
                win=False
                break
        counts[key]=counts.get(key,0)+win
    upper=0
    for key,w in counts.items():
        matching=correct=0
        start=0
        for i,b in enumerate(key+(False,)):
            if not b:
                k=i-start
                matching+=k//2
                correct+=k//2-int(start%2==1 and k>=4 and k%2==0)
                start=i+1
        assert w==2**correct
        upper+=2**matching
    print(n,sum(counts.values()),upper)
print('charged',used)
