from collections import deque
from itertools import product
from math import prod
def experiment(A):
    global units
    size=prod(map(len,A))
    assert units+2*size<=750000
    units+=2*size
    def valid(s):
        p=[0]+[row[v] for row,v in zip(A,s)]
        for x in p:
            for _ in A:x=p[x]
            if x:return False
        return True
    s=(0,)*len(A)
    t=(len(A[0])-1,)+s[1:]
    D={s:0}
    Q=deque([s])
    while Q:
        p=Q.popleft()
        for i,x in enumerate(p):
            for y in [x-1,x+1]:
                if 0<=y<len(A[i]):
                    q=p[:i]+(y,)+p[i+1:]
                    if q not in D and valid(q):
                        Q.append(q)
                        D[q]=D[p]+1
    print(len(A),size,len(D),min(d for q,d in D.items() if q[0]==t[0]),D[t],max(D.values()))
units=0
for n in range(2,10):
    experiment([[j for j in (i-1,i+1,i+2,max(0,i-2)) if j<=n] for i in range(1,n+1)])
print('units with replay',2*units)
