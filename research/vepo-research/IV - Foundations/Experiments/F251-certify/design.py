from itertools import permutations,combinations,combinations_with_replacement
from collections import Counter
count=0
def tick(z=1):
    global count
    assert count+z<=700000
    count+=z
def setup(m,h):
    orders=[w for w in permutations(range(m+h)) if [x for x in w if x>=m]==list(range(m,m+h))]
    groups=[]
    for w in orders:
        seen=0
        gaps=[[0]]
        for x in w:
            if x>=m:gaps.append([])
            else:seen|=1<<x
            gaps[-1].append(seen)
        groups.append(gaps)
    def valid(indices):
        for k in range(1,h+1):
            codes={}
            for x in range(m):
                c=tuple((groups[i][k][0]>>x)&1 for i in indices)
                if tuple(1-b for b in c) in codes:return False
                codes.setdefault(c,[]).append(x)
            for c,xs in codes.items():
                if len(xs)<2:continue
                sides=[]
                for g in (k-1,k):
                    sides.append({(x,y) for x in xs for y in xs if x!=y and not any(
                        s>>y&1 and not s>>x&1 for i in indices for s in groups[i][g])})
                if k==1 and not any(c):
                    if sides[1]:return False
                    continue
                if k==h and all(c):
                    if sides[0]:return False
                    continue
                graph=sides[0]|sides[1]
                for x in xs:
                    graph.update({(a,b) for a,y in graph for z,b in graph if y==z==x})
                if any(a==b for a,b in graph):return False
        return True
    if m==2:
        bits=[(g,x) for g in range(h+1) for x in range(4) if (g,x) not in ((0,0),(h,3))]
        masks=[sum(1<<i for i,(g,x) in enumerate(bits) if x in history[g]) for history in groups]
        bad=[]
        for r in range(1<<len(bits)):
            tick()
            left={w for w,mask in zip(orders,masks) if not mask&r}
            if not left:continue
            todo=[left.pop()]
            for w in todo:
                for i in range(len(w)-1):
                    v=w[:i]+(w[i+1],w[i])+w[i+2:]
                    if v in left:left.remove(v);todo.append(v)
            if left:bad.append(r)
        for i,j in combinations_with_replacement(range(len(orders)),2):
            tick(len(bad))
            assert valid((i,j))==(not any((masks[i]|masks[j])&r==0 for r in bad))
        print('audit',m,h,len(bad))
    def count_design(r):
        yes=0
        first=None
        for idx in combinations_with_replacement(range(len(orders)),r):
            tick()
            if valid(idx):
                yes+=1
                if not first:first=[orders[i] for i in idx]
        print('design',m,h,r,yes,first)
    count_design(2)
    def check_plan(plan):
        tick()
        return valid([orders.index(w) for w in plan])
    seq=tuple(range(m))
    piv=tuple(range(m,m+h))
    assert check_plan([piv[:j]+seq+piv[j:] for j in range(h+1)])
    assert check_plan([tuple(x for x in seq if (x>>j)&1)+piv+tuple(x for x in seq if not ((x>>j)&1))
                       for j in range(m.bit_length()+(m&(m-1)!=0))])
    if h==2:assert check_plan([(m,)+xs+(m+1,) for xs in (seq,seq[::-1])])
    if h==3 and m==3:count_design(3)
for m,h in [(2,1),(2,2),(3,1),(3,2),(3,3),(3,4),(4,2)]:
    setup(m,h)
print(count)
