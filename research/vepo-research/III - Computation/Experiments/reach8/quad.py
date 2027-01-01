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
    a=b=c=0
    for x in r:
        c|=b&x
        b|=a&x
        a|=x
    heavy=r[0] if r else 0
    if len(r)!=4: return a,b,heavy,b,b,c,31,31,31
    x,y,z,w=r
    # Triangle excludes w, star contains x. Forbid triples and larger.
    badstar=(y&z)|(y&w)|(z&w)
    badtri=(w&(x|y|z))|(x&y&z)
    return a,b,heavy,badstar,badtri,c,w,(x|y),(x|y|z)
masks={r:info(r) for r in bit}
def members(s):
    while s:
        x=s&-s
        yield x.bit_length()-1
        s^=x
def keep(r,s,side):
    h,l=(s,r) if side%2 else (r,s)
    mixed=h[0]&l[0]
    # h has the maximum item. side >=4 means max ≤ half (t=0 here).
    # Opposite replacement by a smallest high item at width four.
    mixed &= (l[6]|h[7 if side<4 else 8])
    if side<4:
        if mixed&h[2]: return False
        if not mixed&l[1]:return True
        if mixed&l[1]&h[5]:return False
    elif mixed&h[1]&(h[2]|l[1]):return False
    return not mixed&l[3+(side%4)//2]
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
                    for side in ([0] if min(m,n)==t else [0,1]+([2,4,6] if m-t==4 else [])+([3,5,7] if n-t==4 else [])):
                        dest=0
                        for i in members(v):
                            dest|=move(reps[n][i],t,m,side)
                        if not add(m,dest,seen[n,s]+[(n,v,m,t,side)]): return
    print('closed',len(seen),'steps',checks,'pairs')
    print('orbits',list(map(len,reps)),'basis',list(map(len,minimal)))
    with open('quad.json','w') as f:
        dump([[[r for i,r in enumerate(reps[n]) if s>>i&1] for s in sorted(group)] for n,group in enumerate(minimal)],f)
if __name__=='__main__':run()
