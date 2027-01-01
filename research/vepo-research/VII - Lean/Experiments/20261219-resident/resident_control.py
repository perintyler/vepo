"""Independent schedule enumeration, including alternatives and reload controls."""
from itertools import product, combinations_with_replacement as ordered

def optimum(req, cap, reload=False):
    for k in range(len(req)+1):
        for t in ordered(range(k),len(req)):
            bags = [0]*k
            for i,r in zip(t,req):
                bags[i] |= r
            if not reload:
                for u,v in ordered(range(k),2):
                    for i in range(u+1,v):
                        bags[i] |= bags[u]&bags[v]
            if all(b.bit_count() <= cap for b in bags):
                return k
    return None

def union(xs):
    s = 0
    for x in xs:
        s |= x
    return s

def greedy(req,cap):
    a = k = 0
    while a<len(req):
        b = a
        while b<len(req) and (union(req[:b+1])&union(req[a:])).bit_count()<=cap:
            b += 1
        if b==a:
            return None
        a = b
        k += 1
    return k

def precedence():
    count = 0
    # Every forward partial order on three labels, after topological sorting.
    for ab,ac,bc in product(range(2),repeat=3):
        if ab and bc and not ac:
            continue
        rel = [(p,p) for p in range(3)] + [(i,j) for i,j,b in
            ((0,1,ab),(0,2,ac),(1,2,bc)) if b]
        times = [t for t in product(range(3),repeat=3) if all(t[i]<=t[j] for i,j in rel)]
        for bags in product(range(4),repeat=3):
            if bags[0]&bags[2]&~bags[1]:
                continue
            pairs = {(r,s) for r,s in product((1,2),repeat=2)
                     if any(bags[u]&r and bags[v]&s for u,v in ordered(range(3),2))}
            for req in product(range(4),repeat=3):
                test = all((r,s) in pairs for p,q in rel
                           for r in (1,2) if r&req[p] for s in (1,2) if s&req[q])
                actual = [t for t in times if all(bags[u]&r==r for u,r in zip(t,req))]
                assert test==bool(actual)
                if test:
                    start = tuple(max([0]+[min(i for i,b in enumerate(bags) if b&r)
                                  for p,q in rel if q==x for r in (1,2) if req[p]&r])
                                  for x in range(3))
                    assert start in actual and all(all(x<=y for x,y in zip(start,t)) for t in actual)
                count += 1
    return count

def trap():
    states = [(a,b,c,d) for a,b,c,d in product(range(4),repeat=4)
              if c&1 or d&1 or not b&1]
    obs = lambda a,b,c,d: (a&1,b&1,(c&1,d&1),b>>1)
    choices = []
    for q in range(4):
        good = [s for s in range(16) if all(obs(*x)[q]==obs(0,0,0,0)[q]
                for x in states if all(not s&(1<<i) or v==0 for i,v in enumerate(x)))]
        choices.append([s for s in good if not any(t != s and t&s==t for t in good)])
    assert choices==[[1],[2,12],[12],[2]]
    results = [(optimum(a[:2],2),optimum(a,2),optimum(a,2,True)) for a in product(*choices)]
    assert results==[(1,None,3),(2,3,3)]
    print("legal states",len(states),"minimal certificates",choices,"prefix, full, reload",results)

if __name__ == "__main__":
    total = 0
    for n in range(5):
        for req in product(range(4),repeat=n):
            for cap in range(3):
                assert optimum(req,cap)==greedy(req,cap)
                total += 1
    print("ordered requests",total,"precedence cases",precedence())
    assert optimum((1,2,1),1) is None and optimum((1,2,1),1,True)==3
    bags = (3,6,5)
    assert all(any(b&e==e for b in bags) for e in (3,5,6)) and 7 not in bags
    trap()
