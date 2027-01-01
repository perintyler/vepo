from collections import deque, Counter
from itertools import combinations,permutations
from guards import *
from routing import minimum
c=Counter()
for r in (1,2,3):
    roots=(b'a',b'b',b'c')[:r]
    paths=roots+tuple(p+b'/'+j for p in roots for j in (b'x',b'y'))
    N=range(len(paths))
    blocked=[sum(1<<j for j in N if i==j or paths[i] in prefixes(paths[j]) or paths[j] in prefixes(paths[i])) for i in N]
    def valid(s):
        return all(not(blocked[i]>>j&1) for i,j in combinations(s,2))
    def bit(i):return 1<<i if i<r else 0
    for n in range(0,3 if r<3 else 2):
        rows=[s for s in combinations(N,n) if valid(s)]
        for s in rows:
            # Values 1..n distinct survivors, -1 any disposable constant.
            start=tuple(1+s.index(i) if i in s else 0 for i in N)
            d={(start,0):0}
            q=deque(d)
            while q:
                state,mask=q.popleft()
                occ=sum(1<<i for i in N if state[i])
                def push(a,m):
                    c['arcs']+=1
                    k=(tuple(a),m)
                    if k not in d:
                        d[k]=d[state,mask]+1
                        q.append(k)
                for i in N:
                    if not state[i]:
                        if not occ & blocked[i]:
                            a=list(state);a[i]=-1
                            push(a,mask|bit(i))
                        continue
                    a=list(state);a[i]=0
                    if state[i]<0:push(a,mask|bit(i))
                    for j in N:
                        if i!=j and not (occ^(1<<i)) & blocked[j]:
                            a[j]=state[i]
                            push(a,mask|bit(i)|bit(j))
                            a[j]=0
            for row in rows:
                for t in permutations(row):
                    z=Plan(roots,tuple(sorted((paths[i],Guard.PRESENT) for i in s)),tuple(sorted((paths[j],Original(paths[i])) for i,j in zip(s,t))))
                    got=minimum(z)
                    end=tuple(1+t.index(i) if i in t else 0 for i in N)
                    length=d.get((end,(1<<r)-1))
                    assert length==(None if got is None else len(got.atoms)),(z,length,got)
                    c['targets']+=1
                    if length is None:c['impossible']+=1
                    else:c['steps']+=length
    print(r,c,flush=True)
