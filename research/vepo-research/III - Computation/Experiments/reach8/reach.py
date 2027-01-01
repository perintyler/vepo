"""A row is a tuple of bitsets on five colors. Normalize all color permutations."""
from itertools import combinations, permutations, product
from collections import deque
from functools import lru_cache
pair=[(1<<x)|(1<<y) for x,y in combinations(range(5),2)]
@lru_cache(None)
def key(row):
    return tuple(sorted(sum(1<<i for i,p in enumerate(row) if (p>>j)&1) for j in range(5)))
rep=[{key(r):r for r in product(pair,repeat=n)} for n in range(4)]
def allowed(retire,start):
    if not retire or not start: return True
    for k in (1,2,4,8,16):
        nr=sum(bool(x&k) for x in retire)
        ns=sum(bool(x&k) for x in start)
        if nr and ns and (nr+ns>2 or ((retire[0]|start[0])&k)): return False
    return True
checks=0
@lru_cache(None)
def edge(row,t,m):
    global checks
    ans=set()
    for z in product(pair,repeat=m-t):
        checks+=1
        assert checks<=1000000
        if allowed(row[t:],z):
            ans.add(key(row[:t]+z))
    return frozenset(ans)
def run():
    print('orbits',[len(x) for x in rep])
    first=(0,frozenset(rep[0]))
    seen={first:[]}
    todo=deque([first])
    count=0
    while todo:
        n,reachable=todo.popleft()
        history=seen[n,reachable]
        for order in permutations(range(n)):
            # Rename old items so through items come first, then the marked retirement.
            rows=[tuple(rep[n][r][i] for i in order) for r in sorted(reachable)]
            for m in range(4):
                for t in range(min(m,n)+1):
                    count+=1
                    nxt=frozenset().union(*(edge(r,t,m) for r in rows))
                    new=history+[(order,t,m,len(nxt))]
                    if not nxt:
                        print('empty',new)
                        return
                    if (m,nxt) not in seen:
                        assert len(seen)<5000
                        seen[m,nxt]=new
                        todo.append((m,nxt))
    print('closed',len(seen),'states',count,'actions',checks,'assignment pairs')
    for n in range(4):
        family=[s for k,s in seen if k==n]
        mini=[s for s in family if all(not t<s for t in family)]
        print('n',n,len(family),'minimal',len(mini),[sorted(rep[n][r] for r in s) for s in mini])
if __name__=='__main__':
    run()
