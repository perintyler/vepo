from functools import lru_cache
from itertools import combinations, permutations
from random import Random

states=0
def possible(labels,n=6,b=3):
    support=[sum(1<<x for x in group) for group in labels]
    required=[sum(1<<i for i,p in enumerate(support) if p&~(1<<x)) for x in range(n+1)]
    seen=[sum(1<<i for i,p in enumerate(support) if p&t) for t in range(1<<n)]
    @lru_cache(None)
    def solve(candidates,known,steps):
        global states
        states+=1
        assert states<=1000000
        if not candidates: return True
        if candidates.bit_count()==1 and not required[candidates.bit_length()-1]&~known: return True
        if not steps or candidates.bit_count()>1<<steps: return False
        for t in range(1<<n):
            if solve(candidates&t,known,steps-1) and solve(candidates&~t,known|seen[t],steps-1):
                return True
        return False
    return solve((1<<(n+1))-1,0,b)

def parts(n,m=1):
    if n==0: yield ()
    for k in range(m,n+1):
        for rest in parts(n-k,k):
            yield (k,)+rest

def partition(sizes):
    out=[]
    i=0
    for size in sizes:
        out.append(tuple(range(i,i+size)))
        i+=size
    return out

def bound(sizes,b):
    h=(1<<(b-1))-1
    s=sizes.count(1)
    m=len(sizes)-s
    return s<=b and m<=h-max(0,s-1)

def colored(labels):
    for colors in set(permutations((1,1,1,2,2,3))):
        special={i for item in labels if len(item)==1 for i in item}
        if len({colors[i] for i in special})!=len(special): continue
        if all(len(label)==1 or len({colors[i] for i in label})>=2 for label in labels):
            return True
    return False

def fixed(labels):
    for codes in permutations(range(1,7)):
        for group in labels:
            union=0
            for x in group: union|=codes[x]
            if any(union|word==word and group!=(i,) for i,word in enumerate(codes)): break
        else: return True
    return False

if __name__=='__main__':
    for sizes in parts(6):
        group=partition(sizes)
        x=possible(group)
        y=fixed(group)
        assert x==colored(group)==bound(sizes,3)
        s=sizes.count(1)
        assert y==(s<=3 and len(sizes)<=3+s//3)
        print(sizes,x,y)
    rng=Random(507)
    universe=list(range(6))
    valid=0
    for _ in range(300):
        labels=[tuple(universe)]+[tuple(sorted(rng.sample(universe,rng.randrange(1,5)))) for _ in range(rng.randrange(3,14))]
        x=possible(labels)
        assert x==colored(labels)
        valid+=x
    print('overlap',valid,'of 300 accepted, total states',states)
