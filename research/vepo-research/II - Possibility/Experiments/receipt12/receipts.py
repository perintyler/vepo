from itertools import combinations,product
from functools import cache
from math import comb
from collections import Counter
cost=Counter()
def step(what):
    cost[what]+=1
    if sum(cost.values())>5000000:
        raise RuntimeError('work cap')

def central(f):
    q=1
    while comb(q,q//2)<f:
        q+=1
    return q

def stream(rows,s):
    return tuple(('U',i) if 'U' in [row[x] for x in s] else tuple((i,x,row[x]) for x in s)
                 for i,row in enumerate(rows))

def grid():
    reps=set()
    complete=0
    for flat in product(('U',0,1),repeat=8):
        step('grids')
        rows=tuple(zip(flat[::2],flat[1::2]))
        both=stream(rows,[0,1])
        assert both==tuple(item if item[0]=='U' else item[::-1] for item in stream(rows,[1,0]))
        reps.add(both)
        separate=[stream(rows,[j]) for j in range(2)]
        decoded=tuple('U' if v[0]=='U' else v[0][-1] for i in range(4) for v in (separate[0][i],separate[1][i]))
        assert flat==decoded
        complete+=int('U' not in flat)
    assert len(reps)==5**4
    print('grouped labels',len(reps),'clean grids',complete,'isolated grids',3**8)

def opt(n,rows,rectangles):
    t=len(rows)
    allcells=sum(a<<(n*i) for i,a in enumerate(rows))
    hits=set()
    if rectangles:
        for subset in range(1,1<<t):
            step('rectangles')
            common=(1<<n)-1
            for i,a in enumerate(rows):
                if subset>>i&1:
                    common&=a
            hits.add(sum(common<<(i*n) for i in range(t) if subset>>i&1))
    else:
        for s in range(1,1<<n):
            step('queries')
            hits.add(sum(s<<(i*n) for i,a in enumerate(rows) if s&a==s))
    @cache
    def solve(left):
        if left==0: return 0
        best=n+1
        for h in sorted(hits):
            step('cover')
            if h&(left&-left):
                best=min(best,1+solve(left&~h))
        return best
    ans=solve(allcells)
    solve.cache_clear()
    return ans

def covers():
    cases=0
    for n in range(1,5):
        for t in range(1,4):
            for rows in product(range(1<<n),repeat=t):
                assert opt(n,rows,True)==opt(n,rows,False)
                cases+=1
    print('known patterns',cases)
    for n in range(2,8):
        for f in range(1,n+1):
            rows=[(1<<n)-1-(1<<i) for i in range(f)]
            q=central(f)
            codes=list(combinations(range(q),q//2))[:f]+[tuple(range(q))]*(n-f)
            probes=[sum(1<<i for i,c in enumerate(codes) if j in c) for j in range(q)]
            for a in rows:
                seen=0
                for s in probes:
                    step('construct')
                    if s&a==s: seen|=s
                assert seen==a
            if n<=4:
                assert opt(n,rows,False)==q
    print('known single loss',[(i,central(i)) for i in range(1,8)])

def adaptive(n,t):
    full=(1<<n)-1
    @cache
    def fits(u,r,blocked,q):
        if fits.cache_info().currsize>=99000: raise RuntimeError('states')
        if not blocked and (not r or not u): return True
        if q==0: return False
        for s in range(full,0,-1):
            step('decisions')
            fresh=u&s
            pending=tuple((i,z) for i,b in blocked if (z:=(b if i&s else b&~s)))
            if not (fresh and r) and pending==blocked: continue
            bits=[1<<j for j in range(n) if fresh>>j&1]
            good=True
            for d in range(min(r,len(bits)),-1,-1):
                for bad in combinations(bits,d):
                    step('outcomes')
                    # Duplicate misses have identical remaining requirements.
                    later=tuple(sorted(pending+tuple((i,u^i) for i in bad if u!=i)))
                    if not fits(u&~s,r-d,later,q-1):
                        good=False
                        break
                if not good: break
            if good: return True
        return False
    result=next(i for i in range(1,n+1) if fits(full,t,(),i))
    print('adaptive',n,t,result,'predicted',min(central(n),1+central(t)),'states',fits.cache_info().currsize)
    fits.cache_clear()
    return result
if __name__=='__main__':
    grid()
    covers()
    for n in range(2,6):
        for t in range(1,4):
            adaptive(n,t)
    print(dict(cost))
