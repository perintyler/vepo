from itertools import combinations,permutations
from collections import Counter,deque
from vacancies import relocate
from guards import prefixes
c=Counter()
for n in range(1,6):
    roots=[bytes([i+97]) for i in range(n)]
    paths=roots+[p+b'/'+s for p in roots for s in (b'x',b'y')]
    for size in range(1,n+1):
        for src in combinations(range(n),size):
            if n<=3:
                q=deque([(src,0)])
                d={(src,0):0}
                def bit(i):return (1<<i) if i<n else 0
                while q:
                    state,mask=q.popleft()
                    for token,i in enumerate(state):
                        for j in range(3*n):
                            if j in state or any(a!=i and (paths[a] in prefixes(paths[j]) or paths[j] in prefixes(paths[a])) for a in state):continue
                            result=list(state)
                            result[token]=j
                            key=tuple(result),mask|bit(i)|bit(j)
                            c['edges']+=1
                            if key not in d:
                                d[key]=d[state,mask]+1
                                q.append(key)
            for dst in permutations(range(n),size):
                mapping={roots[i]:roots[j] for i,j in zip(src,dst)}
                z=relocate(roots,mapping)
                fixed=sum(i==j for i,j in zip(src,dst))
                assert len(z.steps)==size+max(z.cycles,z.holes)+(size==n and fixed==0)
                assert z.scratch==(min(2,n) if size==n else 0)
                if n<=3:
                    assert d[dst,(1<<n)-1]==len(z.steps)
                    c['bfs']+=1
                c['scripts']+=1
                c['extra']+=int(size==n and not fixed)
print(c)
