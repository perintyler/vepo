"""Find an inductive family. Item order and antichain dominance are explicit."""
from collections import deque
from functools import lru_cache
from itertools import combinations,permutations,product
from json import dump
N=4
pairs=[(1<<i)|(1<<j) for i,j in combinations(range(5),2)]
rows=[list(product(pairs,repeat=n)) for n in range(N+1)]
def key(row):
    return tuple(sorted(sum(1<<i for i,p in enumerate(row) if (p>>j)&1) for j in range(5)))
reps=[list({key(r):r for r in group}.values()) for group in rows]
index=[{key(r):i for i,r in enumerate(group)} for group in reps]
bit={r:1<<index[n][key(r)] for n,group in enumerate(rows) for r in group}
def info(r):
    a=b=0
    for x in r:
        b|=a&x
        a|=x
    return a,b,r[0] if r else 0,r[1] if len(r)>1 else 0, (r[0]&r[1]&r[2]) if len(r)==3 else (r[0]&r[1]&(r[2]|r[3])|r[2]&r[3]&(r[0]|r[1])) if len(r)==4 else 0
masks={r:info(r) for r in bit}
def members(s):
    while s:
        x=s&-s
        yield x.bit_length()-1
        s^=x
def keep(r,s,side):
    h,l=(s,r) if side%2 else (r,s)
    mixed=h[0]&l[0]
    if not mixed:return True
    if mixed&h[2]:return False
    bad=mixed&l[1]
    if not bad:return True
    if side<2: # two largest on h
        return not bad&(h[3]|l[4])
    return not bad&(l[2]|h[1]) # one on each side
checks=0
@lru_cache(None)
def move(old,t,m,side):
    global checks
    x=masks[old[t:]]
    lead=old[:t]
    result=0
    if t==len(old) and t==0: return (1<<len(reps[m]))-1
    for new in rows[m-t]:
        checks+=1
        if keep(x,masks[new],side): result|=bit[lead+new]
    assert checks<=25000000
    return result
def variants(n,s):
    return {sum(bit[tuple(reps[n][i][j] for j in p)] for i in members(s)) for p in permutations(range(n))}
def run():
    minimal=[set() for _ in rows]
    todo=deque()
    seen={}
    def add(n,s,path):
        if not s:
            print('empty',path,checks); return False
        if any(t&s==t for t in minimal[n]): return True
        for x in variants(n,s):
            minimal[n].difference_update([y for y in minimal[n] if x&y==x])
            minimal[n].add(x)
        todo.append((n,s))
        seen[n,s]=path
        assert len(seen)<=5000
        return True
    add(0,1,[])
    while todo:
        n,s=todo.popleft()
        if s not in minimal[n]:continue
        for v in sorted(variants(n,s)):
            for m in range(N+1):
                for t in range(min(m,n)+1):
                    for side in range(4 if min(m,n)-t>=2 else 2 if min(m,n)>t else 1):
                        if side<2 and min(m,n)-t<2: side+=2
                        dest=0
                        for i in members(v):
                            dest|=move(reps[n][i],t,m,side)
                        if not add(m,dest,seen[n,s]+[(n,v,m,t,side)]): return
    print('closed',len(seen),'steps',checks,'pairs')
    print('orbits',list(map(len,reps)),'basis',list(map(len,minimal)))
    with open('twohigh.json','w') as f:
        dump([[[r for i,r in enumerate(reps[n]) if s>>i&1] for s in sorted(group)] for n,group in enumerate(minimal)],f)
if __name__=='__main__':run()
