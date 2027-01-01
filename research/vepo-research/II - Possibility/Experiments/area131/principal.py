from baseline import *
from collections import defaultdict,deque
from itertools import permutations

def inputs():
    for line in Path(__file__).with_name('first.log').read_text().splitlines():
        if line.startswith('path '):
            _,tag,p=line.split()
            yield tag,list(map(int,p.split(',')))
def push(w,k,n):
    w[k]+=n
    if w[k]>40000000:raise OverflowError(k)
def partition(f,x,z,w):
    y=z^x
    n=y.bit_count()
    if n<=1:return []
    v=f.cost(z)-f.cost(x)
    push(w,'terms',3*(len(f.old)+len(f.new)))
    big=1+(3*f.total+1)*n
    arcs=defaultdict(Counter)
    s,t=-1,-2
    def link(a,b,c):
        arcs[a][b]+=c
        arcs[b][a]+=0
    for b in bits(y):
        if v>0:link(s,b,v)
        elif v<0:link(b,t,-v)
    for i,(a,r) in enumerate(f.old.items()):
        if a&x or not a&y:continue
        link(('a',i),t,r*n)
        for b in bits(a&y):link(b,('a',i),big)
    for i,(a,r) in enumerate(f.new.items()):
        if a&~z or not a&y:continue
        link(s,('b',i),r*n)
        for b in bits(a&y):link(('b',i),b,big)
    while True:
        pred={s:None}
        Q=deque([s])
        while Q and t not in pred:
            a=Q.popleft()
            push(w,'arcs',len(arcs[a]))
            for b,c in arcs[a].items():
                if c and b not in pred:
                    pred[b]=a
                    Q.append(b)
        if t not in pred:break
        c=big
        a=t
        while a!=s:
            c=min(c,arcs[pred[a]][a])
            a=pred[a]
        a=t
        while a!=s:
            arcs[pred[a]][a]-=c
            arcs[a][pred[a]]+=c
            a=pred[a]
    h=x|sum(b for b in bits(y) if b in pred)
    w['queries']+=1
    if h==x:return []
    assert h!=z and (f.cost(h)-f.cost(x))*n<(h^x).bit_count()*v
    return partition(f,x,h,w)+[h]+partition(f,h,z,w)
def ordered(perm,parts):
    return [b for x,z in zip(parts,parts[1:]) for b in perm if b&(z^x)]
def test():
    cost=lambda x:(x&1)+2*(x&6).bit_count()+100*int((x&6) in (2,4))
    assert min(range(8),key=lambda x:cost(x)*2-3*x.bit_count())==1
    assert [max(map(cost,accumulate(p,or_))) for p in [(2,4,1),(1,2,4)]]==[102,103]
    rng=Random(13101)
    for n in range(2,8):
        for _ in range(12):
            m=[rng.randrange(1<<n) for j in range(6)]
            g=[[(rng.randrange(6),rng.choice([0]+[i*t for i in labels(v) for t in [-1,1]])) for j in range(2)] for v in m]
            f=Family(fixture=(g,m,n))
            z=f.U^rng.choice(list(bits(f.U)))
            parts=[0]+partition(f,0,z,Counter())+[z]
            for x,y in zip(parts,parts[1:]):
                assert all((f.cost(t)-f.cost(x))*(x^y).bit_count()>=(f.cost(y)-f.cost(x))*(x^t).bit_count() for t in range(z+1) if t&x==x and t&y==t)
            for p in permutations(bits(z)):
                assert sum(map(f.cost,accumulate(ordered(p,parts),or_)))<=sum(map(f.cost,accumulate(p,or_)))
if __name__=='__main__':
    test()
    for tag,path in inputs():
        f,_,L=get(tag)
        w=Counter()
        C=plan(tag)['core']
        i=next(i for i,v in enumerate(path) if v&C==C)
        x,z=path[i-1:i+1]
        parts=[0]+partition(f,0,x,w)+[x,z]+partition(f,z,f.U,w)+[f.U]
        sizes=[(b^a).bit_count() for a,b in zip(parts,parts[1:])]
        order=ordered([a^b for a,b in zip(path,path[1:])],parts)
        new=list(accumulate(order,or_,initial=0))
        assert sum(map(f.cost,new))<=sum(map(f.cost,path))
        print(tag,max(sizes),sizes,max(map(f.cost,new))-L,sum(map(f.cost,new)),w)
