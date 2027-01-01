"""Independent recursive comparison with full portfolios and all subpools."""
from functools import cache
from itertools import combinations
from collections import Counter
from capacity import plans, diagnose, choose

metrics=Counter()
def check(n,forbidden):
    vertices=tuple(1<<i for i in range(n))
    legal=[x for x in range(1<<n) if not any(e&x==e for e in forbidden)]
    @cache
    def oracle(possible,rounds):
        metrics['states']+=1
        if len(possible)<=1:
            return True
        if len(possible)>2**sum(rounds):
            return False
        if not rounds:
            return False
        for k in range(1,rounds[0]+1):
            for probes in combinations(legal[1:],k):
                metrics['batch attempts']+=1
                groups={}
                for x in possible:
                    groups.setdefault(tuple(bool(x&p) for p in probes),[]).append(x)
                if len(groups)>1 and all(oracle(tuple(g),rounds[1:]) for g in groups.values()):
                    return True
        # The first round can be unused.
        return oracle(possible,rounds[1:])
    settings=[(1,)*i for i in range(0,n+1)]
    if n<=4:
        settings+=[(2,1),(1,2),(2,2)]
    for rounds in settings:
        got=plans(legal,rounds)
        weights=list(range(1,n+1))
        best=0
        for mask in range(1<<n):
            possible=(0,)+tuple(v for v in vertices if v&mask)
            metrics['comparisons']+=1
            assert (mask in got)==oracle(possible,rounds)
            if mask not in got:
                continue
            best=max(best,sum(i+1 for i in range(n) if mask>>i&1))
            for fault in possible:
                used=[]
                def ask(batch):
                    assert all(q in legal and q&mask==q for q in batch)
                    used.extend(batch)
                    return [int(bool(q&fault)) for q in batch]
                assert diagnose(got[mask],ask)==fault
                assert len(used)<=sum(rounds)
                metrics['diagnoses']+=1
        assert choose(got,weights)[1]==best
    metrics['instances']+=1

for n in range(1,6):
    edges=[(1<<i)|(1<<j) for i,j in combinations(range(n),2)]
    for z in range(1<<len(edges)):
        check(n,[e for j,e in enumerate(edges) if z>>j&1])
check(4,[7,14]) # three-way conflicts
print(sorted(metrics.items()))
assert metrics['states']<=5000000 and metrics['batch attempts']<=10000000
for b in range(1,6):
    k=1<<b
    easy=[(1<<i) | ((1<<(k+j)) if j<k-1 else 0) for i in range(k) for j in range(k)]
    hard=[]
    for g in range(k//2):
        for j in range(1,k+1):
            for code in [j,j^((1<<(b+2))-1)]:
                hard.append(code<<(g*(b+2)))
    for case,codes in enumerate((easy,hard)):
        assert len(set(codes))==k*k and 0 not in codes
        degrees=[0]*len(codes)
        for i,j in combinations(range(len(codes)),2):
            if case==0:
                edge=i//k!=j//k and i%k!=j%k
            else:
                edge=i//(2*k)!=j//(2*k) or i//2==j//2
            if edge:
                assert not (codes[i]&codes[j])
                degrees[i]+=1
                degrees[j]+=1
        assert set(degrees)=={(k-1)**2}
    assert sum(min(k,1<<i) for i in range(k+b-1))==k*k-1
    print(k,k*k,max(easy).bit_length(),max(hard).bit_length(),k+b)
for action in (lambda:plans([0,1,3],[1]),lambda:diagnose(((1,),),lambda qs:[None])):
    try:
        action()
    except ValueError:
        pass
    else:
        raise AssertionError("invalid input accepted")
# Interaction-only failure passes both singletons while joint fails.
assert diagnose(((1,),(2,)),lambda qs:[int(q==3) for q in qs])==0
assert diagnose(((3,),(1,)),lambda qs:[int(q==3) for q in qs])==2
print("out-of-model interaction aliases fault 2")
