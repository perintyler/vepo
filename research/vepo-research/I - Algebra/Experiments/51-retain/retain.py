from itertools import product, permutations, combinations
from collections import Counter

def normal(seq,w,k,b):
    seen=set()
    out=[]
    for x in seq:
        if x in seen:
            continue
        s=[w[y] for y in seen if w[y]<=w[x]]
        room=b-sum(s)
        if len(s)<k and w[x]<=room and (len(s)<k-1 or all(w[y]>room for y in seen if w[y]>w[x])):
            out.append(x)
        seen.add(x)
    return tuple(out)

def fill(seq,w,cache,k,b):
    s=set(cache)
    room=b-sum(w[x] for x in s)
    assert len(s)<=k and room>=0
    for x in seq:
        if x not in s and len(s)<k and w[x]<=room:
            s.add(x)
            room-=w[x]
    return frozenset(s)

def bound(k,b,low):
    t=b//k
    return sum(b//i for i in range(t+1,b+1))+(t+1-low)*(k-1)+(b%k==0 and t>=low)

def longest(k,b,low):
    v=[]
    for w in range(b,low-1,-1):
        v.extend([w]*(b//w if w>b//k else k-1+(w*k==b)))
    assert len(v)==bound(k,b,low)
    assert normal(range(len(v)),v,k,b)==tuple(range(len(v)))
    return v

def words(n):
    for j in range(n+1):
        yield from permutations(range(n),j)

def contexts(n,w,k,b,low):
    for size in range(min(n,k)+1):
        for group in combinations(range(n),size):
            p=sum(w[x] for x in group)
            if p>b:
                continue
            yield group,w
            for f in range(1,k-size+1):
                for c in range(f*low,b-p+1):
                    yield group+tuple(range(n,n+f)),w+(low,)*(f-1)+(c-low*(f-1),)

def tiny(k,b,low,c):
    for w in product(range(low,b+1),repeat=3):
        atlas={}
        tests=list(contexts(len(w),w,k,b,low))
        for u in words(3):
            z=normal(u,w,k,b)
            assert normal(z,w,k,b)==z and len(z)<=bound(k,b,low)
            sig=[]
            for seed,v in tests:
                c['states']+=1
                assert c['states']<=1000000
                s=fill(u,v,seed,k,b)
                assert s==fill(z,v,seed,k,b)==fill(u+u[::-1],v,seed,k,b)
                sig.append(s)
            assert atlas.setdefault(tuple(sig),z)==z,(u,w,k,b,low)
            c['words']+=1
        c['classes']+=len(atlas)

if __name__=='__main__':
    c=Counter()
    for low in [0,1]:
        for k in range(1,4):
            for b in range(5):
                tiny(k,b,low,c)
    print(c,flush=True)
    for low in [0,1]:
        for k in range(1,8):
            for b in range(33):
                longest(k,b,low)
    for low in [0,1]:
        print('limit',low,bound(128,4*1024*1024,low))
    u=tuple(range(129))
    w=[1]*129
    for seq in [u,u[::-1]]:
        assert normal(seq,w,128,2**22)==seq[:128]
        assert fill(seq,w,[],128,2**22)==frozenset(seq[:128])
    print('underfilled',normal((0,1,2),(4,1,2),2,6))
