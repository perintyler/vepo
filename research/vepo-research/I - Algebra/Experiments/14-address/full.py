from itertools import product
from collections import Counter
from oracle import verify,Edit
stats=Counter()
for n in range(1,4):
    for row in product(b'ab',repeat=n):
        source=bytes(row)
        choices=[]
        for p in range(n+1):
            for m in range(min(1,n-p)+1):
                old=source[p:p+m]
                others=[i for i in range(n+1) if i!=p and source.startswith(old,i)]
                for mask in range(1<<len(others)):
                    starts=tuple(sorted([p]+[i for j,i in enumerate(others) if mask>>j&1]))
                    for new in (b'',b'a',b'b'):
                        choices.append(Edit(old,new,p,starts))
        for e,f in product(choices,repeat=2):
            if e.intended+len(e.old)<f.intended:
                verify(source,[e,f],[2,1],stats)
    print(n,dict(stats),flush=True)
