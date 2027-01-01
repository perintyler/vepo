from packed import *
n,r,e,seq=data()
m,root,reach,free=setup(n,r,seq)
s=Sift(m,root)
for _ in range(2): s.sweep(n-len(free))
a,b=s.result()
t,u,*_=saved()
assert list(t.level)==s.order
stack=[(b,u)]
seen=set()
while stack:
    i,j=stack.pop()
    if (i,j) in seen: continue
    seen.add((i,j))
    k,l,h,d=a.nodes[i]
    k2,l2,h2,d2=t.nodes[j]
    assert (k,d)==(k2,d2)
    if i: stack.extend([(l,l2),(h,h2)])
print('equal normalized functions',len(seen))
rng=random.Random(924)
for _ in range(160):
    mask=rng.getrandbits(n)
    def score(obj,v):
        seq=list(obj.level)
        y=sum(mask>>(i-1)&1 for i in free)
        while v:
            k,l,h,w=obj.nodes[v]
            v=l
            if mask>>(seq[k]-1)&1:
                v=h
                y+=w
        return y
    assert score(m,root)==score(t,u)
print('replayed original order',160)
