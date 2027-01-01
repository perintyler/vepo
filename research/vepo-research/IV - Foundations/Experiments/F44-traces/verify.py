from collections import Counter, defaultdict
from functools import cache
from itertools import product, combinations
from math import comb
if not __debug__:raise RuntimeError
events=Counter(reserve=8000)
def tick(key,n=1):
    if events.total()+n>190000:raise RuntimeError(events)
    events[key]+=n
def bits(mask):
    while mask:
        a=mask&-mask
        yield a
        mask-=a

def build(n):
    # Point masks are bitsets indexed by binary words.
    N=1<<n
    full=(1<<N)-1
    cubes=[]
    for spec in product((0,1,2),repeat=n):
        cube=sum(1<<j for j in range(N) if all(c==2 or c==j>>i&1 for i,c in enumerate(spec)))
        cubes.append(cube)
    @cache
    def partition(mask,left):
        tick("partial")
        if not left:return [()] if not mask else []
        if mask.bit_count()<left:return []
        return [(c,)+tail for c in cubes if c&mask==c and c&(mask&-mask) for tail in partition(mask^c,left-1)]
    families=partition(full,n+1)
    tick("partition",len(families))
    chains=[p for p in families if sorted(c.bit_count() for c in p)==[1]+[1<<j for j in range(n)]]
    # Sizes force nesting by peeling the unique half each time.
    gens=[[i^(1<<j) for i in range(N)] for j in range(n)]
    for j in range(1,n):
        gens.append([i^(3<<(j-1)) if (i>>(j-1))&3 in (1,2) else i for i in range(N)])
    def reps(m):
        todo={sum(t) for t in combinations(bits(full),m)}
        acc=0
        while todo:
            seed=min(todo)
            todo.remove(seed)
            stack=[seed]
            while stack:
                x=stack.pop()
                acc+=1
                for perm in gens:
                    y=sum(1<<perm[b.bit_length()-1] for b in bits(x))
                    if y in todo:
                        todo.remove(y)
                        stack.append(y)
            tick("representative")
            yield seed
        assert acc==comb(N,m)
    return families,chains,reps

@cache
def hit(cubes):
    tick("hit")
    if not cubes:return 0
    c=min(cubes,key=lambda c:(c.bit_count(),c))
    return 1+min(hit(tuple(x for x in cubes if not x&b)) for b in bits(c))

def finish(rows,parts):
    @cache
    def remaining(reply):
        tick("group")
        # Need a transversal of every unseen cell in all compatible partitions.
        all_cells=sorted(x for x in groups[reply] if not x&rows)
        minimal=tuple(x for x in all_cells if not any(y!=x and y&x==y for y in all_cells))
        return hit(minimal)
    groups=defaultdict(set)
    for p in parts:
        key=tuple(c for c in p if c&rows)
        groups[key].update(p)
    return max(map(remaining,groups))

for n in range(1,5):
    families,chains,reps=build(n)
    print("n",n,"parts",len(families),"chains",len(chains),events.total(),flush=True)
    costs=[]
    for m in range(min(7,1<<n)):
        paths=list(reps(m))
        pair=[m+min(finish(rows,p) for rows in paths) for p in (chains,families)]
        print(m,len(paths),pair,events.total(),flush=True)
        costs.append(pair)
    want={1:[2,2],2:[3,3],3:[4,4],4:[6,7]}[n]
    assert list(map(min,zip(*costs)))==want
print(events,events.total())

