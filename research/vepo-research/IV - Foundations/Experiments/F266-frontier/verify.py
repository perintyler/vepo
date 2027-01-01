from itertools import combinations,product
from math import comb
def arcs(n,w):return [(i,j) for i,j in combinations(range(n),2) if j-i<=w]
def reports(n):
    return [[(i,j) for i in [j-1,j-3] if i>=0] for j in range(1,n)]+[[(i,j) for j in [i+1,i+3] if j<n] for i in range(n-1)]
def graph(n,w,E):
    global count
    count+=1
    assert count<=cap
    pred=[[] for _ in range(n)]
    child=[[] for _ in range(n)]
    for a,b in sorted(E):
        pred[b].append(a);child[a].append(b)
    if not all(pred[1:]+child[:-1]):return None
    wide=0
    for k in range(1,n):
        count+=1
        assert count<=cap
        M=[i for i in range(k) if min(child[i])>=k]
        assert 1<=len(M)<=w
        if len(M)==w:
            wide+=1
            assert M==list(range(k-w,k))
            if wide==1:
                x=k-1
                y,=pred[x]
                assert y==k-w-1 and len(child[y])>1
                z=child[y][0]
                assert z in M and z!=x
                a=b=0
                u,v=x,z
            else:
                oldest=k-w-1
                assert child[oldest]==[k-1] and pred[k-1]==[oldest]
                if u==oldest:u=k-1;a+=1
                if v==oldest:v=k-1;b+=1
            assert abs(b-a)<=1
            def decode(u,index,delta,rest):
                advances=0
                while True:
                    parent,=pred[u]
                    if len(child[parent])>1:break
                    u=parent
                    advances+=1
                v=child[parent][index]
                for _ in range(advances+delta):v,=child[v]
                return v
            assert decode(u,child[y].index(z),b-a,set(M)-{u,v})==v
            assert {u,v}<=set(M)
        else:wide=0
        old=set(M)
        for j in reversed(range(n)):
            if j in old:old.update(pred[j])
        assert old==set(range(k))
    return True

regular=[(n,w) for w in (3,4) for n in range(2,7)]
alternating=range(2,11,2)
extra=[(w,L) for w in range(2,6) for L in range(1,6)]
cap=sum(n*2**len(arcs(n,w)) for n,w in regular)+sum(n*2**(2*max(0,n-3)) for n in alternating)+sum(comb(L+w-1,w-1) for w,L in extra)
assert cap<=420000
count=0
print('cap',cap)
for n,w in regular:
    edges=arcs(n,w)
    print('regular',n,w,sum(bool(graph(n,w,{e for i,e in enumerate(edges) if mask>>i&1})) for mask in range(2**len(edges))))
for n in alternating:
    local=0
    for choice in product(*reports(n)):
        assert graph(n,3,set(choice))
        local+=1
    print('alternating',n,local)
for w,L in extra:
    m=w-1
    depths=set()
    for a in product(range(L+1),repeat=m):
        if sum(a)>L:continue
        count+=1
        assert count<=cap
        early=[i for i in range(m) for _ in range(a[i])]+[None]*(L-sum(a))
        late=[i for i in range(m) for _ in range(L-a[i])]+[None]*sum(a)
        t=0
        last=[0]*m
        length=[0]*m
        for j,extra_id in enumerate(early+late):
            for e in [None,extra_id]:
                for i in range(m):
                    for _ in range(1+(e==i)):
                        t+=1
                        assert 1<=t-last[i]<=w
                        last[i]=t;length[i]+=1
            if j==L-1:depths.add(tuple(length))
        assert len(set(length))==1 and t+1-min(last)<=w
    assert len(depths)==comb(L+m,m)
    if L==5:print('lower',w,L,t+2,len(depths))
print('count',count)
