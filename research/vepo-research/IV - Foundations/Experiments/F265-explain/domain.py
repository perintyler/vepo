from math import comb,factorial,e
from itertools import combinations,permutations
from functools import cache
trees=sum((1<<n)*sum(comb(2*l-2,l-1)//l*comb(n+l-2,2*l-2) for l in range(1,n+1)) for n in range(1,7))
sorts=sum(factorial(n)+(1+n*n)*(3**comb(n,2) if n<5 else n*n+1) for n in range(2,9))
cuts=sum((n-1)*4**n for n in range(2,7))
limit=trees+sorts+cuts
assert limit<=460000
print('reserve',trees,sorts,cuts,limit)
count=0
def tick(num=1):
    global count
    assert count+num<=limit
    count+=num

def less(x,y):
    return x<y and not y.startswith(x)
def valid(dom):
    occupied={x[:i] for x in dom for i in range(len(x)+1)}
    return all((x+'0' in occupied)==(x+'1' in occupied) for x in occupied)
def answer(D,S):
    if any(less(D[x],D[y]) for x in set(range(len(D)))-S for y in S):
        return None
    for p in sorted({v[:i] for v in D for i in range(len(v)+1)},key=lambda v:(-len(v),v)):
        base=[i for i,v in enumerate(D) if v==p]
        inside=[i for i in base if i in S]
        outside=[i for i in base if i not in S]
        if not base:continue
        L=list(D)
        if inside and outside:
            x,y=outside[0],inside[0]
            L[x]+='0';L[y]+='1'
            return L,x,y
        a=base[0]
        for c in '01':
            q=p+c
            opp=[i for i,v in enumerate(D) if v.startswith(q) and (i in S)!=(a in S)]
            if not opp:continue
            assert all((i in S)!=(a in S) for i,v in enumerate(D) if v.startswith(q))
            bit='1' if a in S else '0'
            other='0' if a in S else '1'
            L[a]=q+bit
            b=next((i for i in opp if D[i]==q),None)
            if b is None:b=next(i for i in opp if D[i].startswith(q+other))
            else:L[b]+=other
            return (L,b,a) if a in S else (L,a,b)
    return None

for n in range(1,7):
    pending=[('',)*n];seen=set(pending);terminal=0
    while pending:
        D=pending.pop()
        assert valid(D)
        if all(less(x,y) or less(y,x) for x,y in combinations(D,2)):
            terminal+=1
            assert 2**sum(map(len,D))>=n**n
        for mask in range(1<<n):
            tick()
            S={i for i in range(n) if mask>>i&1}
            result=answer(D,S)
            if result is None:
                pairs=[(D[x],D[y]) for x in set(range(n))-S for y in S]
                assert any(less(x,y) for x,y in pairs) or all(less(y,x) for x,y in pairs)
                continue
            L,x,y=result
            assert x not in S and y in S and less(L[x],L[y])
            assert all(t.startswith(s) for s,t in zip(D,L))
            assert 0<sum(map(len,L))-sum(map(len,D))<=3 and valid(L)
            key=tuple(sorted(L))
            if key not in seen:seen.add(key);pending.append(key)
    print('tree',n,len(seen),terminal)

def centroid(n):
    words=tuple(permutations(range(n)))
    tick(len(words))
    @cache
    def solve(rows):
        tick(1+n*n)
        if len(rows)==1:return 0
        order=sorted(range(n),key=lambda i:sum(w[i] for w in rows))
        for k in range(1,n):
            yes=tuple(w for w in rows if all(w[i]<k for i in order[:k]))
            if len(yes)<len(rows):break
        children=[yes]
        for x in order[k:]:
            for y in order[:k]:
                sub=tuple(w for w in rows if w[x]<w[y])
                assert len(sub)<=len(rows)*(1-1/e)
                if sub:children.append(sub)
        assert all(0<len(c)<len(rows) for c in children)
        if n>4:return 1+solve(max(children,key=len))
        return 1+max(map(solve,children))
    longest=solve(words)
    print('centroid',n,longest,solve.cache_info().currsize)
    solve.cache_clear()
for n in range(2,9):centroid(n)
for n in range(2,7):
    def answers(w,S):
        return {(x,y) for i,x in enumerate(w) if x not in S for y in w[i+1:]
                if y in S and (x-y)%2} or {None}
    hits=[]
    for i in range(1,n):
        j=2*i-2
        w=list(range(2*n))
        v=w.copy();v[j],v[j+2]=w[j+2],w[j]
        hit=0
        for mask in range(1<<(2*n)):
            tick()
            S={a for a in w if mask>>a&1}
            if answers(w,S).isdisjoint(answers(v,S)):
                hit+=1
                assert set(w[:max(0,j-1)])<=S<=set(w[:j+4])
        hits.append(hit)
    print('separators',n,hits)
print('total',count)
