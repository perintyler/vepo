from early import *
import math
dom,boxes,costs,order=json.loads((base/'public.json').read_bytes())
def price(p,m):
    return max(c for i,c in enumerate(costs[p]) if (m>>i)&1)
total=B.copy()
for p,n,ops in rows:
    assert n==B[p].bit_count() and ops==sorted(ops)
    for c,b in ops:
        assert b&(b-1)==0 and b and not total[p]&b and dom[p]&b
        assert price(p,b)-price(p,B[p])==c>=0
        total[p]|=b
assert sorted([[p,b] for p,n,ops in rows for c,b in ops])==sorted(order)
assert all(any(not total[p]&m for p,m in box) for box in boxes)
assert sum(price(p,m) for p,m in B.items())==12243
assert math.prod(m.bit_count() for m in B.values())==16
Q=88
value,table,front,rest,policy,slab,stride=early((8,8,3,8),orders()[0],Q)
stats=Counter()
bad=Counter()
def walk(i,e,q,f,V,C,t,h,passes,miss):
    stats['nodes']+=1
    assert stats['nodes']<=500000
    assert e>=0 and q>=0 and f>=0
    if i==len(rest):
        assert V>=value and C<=20
        stats['leaves']+=1
        stats['min']=min(stats.get('min',10**30),V)
        stats['max']=max(stats['max'],Q-q)
        if V<10**12: bad[miss]+=1
        return
    p,n,ops=rest[i]
    act=policy[i][t,h][f*slab+e*stride+q]
    if act==2:
        b=ops[t][1]
        walk(i,e,q-1,f,V,C,t+1,h,passes|b,miss)
        if f: walk(i,e,q-1,f-1,V,C,t+1,h+1,passes,miss+(p,))
    else:
        m=B[p]|(passes if act else 0)
        extra=price(p,m)-price(p,B[p])
        allowance=ops[t-1][0] if act and t>h else 0
        assert extra<=allowance
        walk(i+1,e-allowance,q,f,V*m.bit_count(),C+extra,0,0,0,miss)
def begin(T,M,miss):
    P=tuple(tuple(sum(1 for c,b in ops if b&m and c==k) for k in (1,2)) for (p,n,ops),m in zip(front,M))
    a=table[T,P]
    if type(a)==int:
        p,_,ops=front[a]
        t=list(T)
        t[a]+=1
        m=list(M)
        m[a]|=ops[T[a]][1]
        begin(tuple(t),m,miss)
        if len(miss)<2: begin(tuple(t),M,miss+(p,))
    else:
        C=V=0
        V=1
        for (p,n,ops),cap,m in zip(front,a,M):
            mask=B[p]|sum(b for c,b in ops if c<=cap and m&b)
            V*=mask.bit_count()
            C+=price(p,mask)-price(p,B[p])
        assert C<=sum(a)
        walk(0,20-sum(a),Q-sum(T),2-len(miss),V,C,0,0,0,miss)
begin((0,)*4,[0]*4,())
print(stats,len(bad),sum(bad.values()))
print(bad.most_common(10))
