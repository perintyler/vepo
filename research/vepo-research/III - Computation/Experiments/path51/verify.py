import sys
from random import Random
from itertools import combinations
left=400000
def pay(n=1):
    global left
    assert n<=left
    left-=n
print(sys.version)
def syndrome(x):
    r=0
    while x:
        pay()
        r^=x.bit_length()
        x^=1<<(x.bit_length()-1)
    return r

batches=[]
depth=[]
for d in range(8):
    N=1<<d
    pay(N)
    C=[x for x in range(N) if syndrome(x)==0]
    if d==5:C=[0,31]
    for x,y in combinations(C,2):
        pay()
        assert (x^y).bit_count()>=3
    for k in range(d+1):
        for keep in combinations(range(d),k):
            pay(len(C)+1)
            mask=sum(1<<i for i in keep)
            used={x&mask for x in C}
            if len(used)<1<<k:break
        else:continue
        break
    missing=d-k if d else -1
    depth.append(1+(depth[missing] if d else 0))
    batches.append(C)
    print('batch',d,C,'hole',missing,'rounds',depth[-1])
assert depth==[1,2,3,3,4,4,4,4]
print('setup',400000-left)

def trial(d,style,rng):
    def tree(coords):
        pay()
        if not coords or (style=='big' and len(coords)==2) or (style=='mix' and len(coords)<=2 and rng.randrange(3)==0):
            return None
        i=coords[0] if style=='fixed' else rng.choice(coords)
        other=tuple(c for c in coords if c!=i)
        return (i,tree(other),tree(other))
    root=tree(tuple(range(d)))
    def query(x):
        pay(d+1)
        path=[]
        cur=root
        while cur:
            i=cur[0]
            b=(x>>i)&1
            path.append((i,b))
            cur=cur[1+b]
        return tuple(path)
    expected=set(map(query,range(1<<d)))
    # A path prefixes a coordinate assignment on an exposed tree.
    got=set()
    front=[()]
    waves=[]
    while front:
        selected=[]
        for prefix in front:
            pay(d+1)
            fixed=dict(prefix)
            coords=[j for j in range(d) if j not in fixed]
            base=sum(b<<i for i,b in prefix)
            for idx in batches[len(coords)]:
                pay(len(coords)+1)
                selected.append((base+sum(((idx>>j)&1)<<i for j,i in enumerate(coords)),prefix))
        fresh={}
        waves.append(len(selected))
        for x,pre in selected:
            path=query(x)
            assert path[:len(pre)]==pre and path not in got
            got.add(path)
            pay(len(path)-len(pre)+1)
            fresh[pre]=False
            for j in range(len(pre),len(path)):
                i,b=path[j]
                fresh[path[:j+1]]=False
                fresh.setdefault(path[:j]+((i,1-b),),True)
        front=[p for p,pending in fresh.items() if pending]
    assert got==expected and len(waves)<=depth[d]
    return waves

rng=Random(511219)
for style in ('fixed','singleton','big','mix'):
    for d in range(2,8):
        k=1 if style=='fixed' else 3
        tests=[trial(d,style,rng) for _ in range(k)]
        if d>=6:print(style,d,tests)
print('charges',400000-left)

