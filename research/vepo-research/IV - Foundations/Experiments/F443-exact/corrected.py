from collections import Counter
from itertools import combinations,product
from math import factorial,comb,log
units=0
def charge(n):
    global units
    assert units+n<=749500
    units+=n

def partitions(s):
    charge(1)
    if not s:
        yield ()
        return
    for p in combinations(s[1:],2):
        for tail in partitions(tuple(x for x in s[1:] if x not in p)):
            yield ((s[0],*p),)+tail

def classify(g):
    labels={}
    for x in g: labels.setdefault(x%3,x)
    c=set(labels.values())
    for x in g:
        if x not in c:
            j=next((x+k)%3 for k in (1,2) if (x+k)%3 not in labels)
            labels[j]=x
    return sum(j<<(2*x) for j,x in labels.items()),sum(1<<(x*12+y) for x,y in combinations(g,2))

for m in range(2,5):
    n=m*3
    table={g:classify(g) for g in combinations(range(n),3)}
    seen={}
    for gs in partitions(tuple(range(n))):
        charge(m)
        code=sum(table[g][0] for g in gs)
        edges=sum(table[g][1] for g in gs)
        count,mask=seen.get(code,(0,0))
        seen[code]=(count+1,edges|mask)
    hist=Counter()
    for code,(count,mask) in seen.items():
        charge(6*m)
        lanes=[[] for _ in range(3)]
        loss=[0]*3
        for x in range(n):
            j=(code>>(2*x))&3
            lanes[j].append(x)
            loss[j]+=int(j!=x%3)
        assert all(len(s)==m for s in lanes)
        displaced=sum(1<<x for x in range(n) if (code>>(2*x))&3!=x%3)
        def moved(x): return displaced>>x&1
        def known(x,y):
            if moved(x) and moved(y): return x%3!=y%3
            if moved(y): x,y=y,x
            return moved(x) and y%3==x%3 and y>x
        tips=[[set() for _ in range(3)] for _ in range(3)]
        oracle=[[set() for _ in range(3)] for _ in range(3)]
        charge(3*m*m)
        for i,j in combinations(range(3),2):
            for x,y in product(lanes[i],lanes[j]):
                impossible=not mask>>(min(x,y)*12+max(x,y))&1
                if impossible:
                    oracle[i][j].add(x)
                    oracle[j][i].add(y)
                if known(x,y):
                    assert impossible
                    tips[i][j].add(x)
                    tips[j][i].add(y)
        def price(t):
            best=2
            for i in range(3):
                s,r=t[i][(i+1)%3],t[i][(i+2)%3]
                if s and r and len(s|r)>1: return 0
                if s or r: best=1
            return best
        predicted=(2 if max(loss)==0 else 1 if min(loss)==0 or
                   (max(loss)==1 and displaced==7<<(n-3)) else 0)
        assert price(tips)==price(oracle)==predicted
        hist[predicted]+=count
    total=factorial(n)//(6**m*factorial(m))
    rainbow=factorial(m)**2
    cycle=2*((m-1)*(m-2))**3*factorial(m-3)**2 if m>=3 else 0
    assert hist[2]==rainbow and hist[1]==3*total*3**m//comb(n,m)-3*rainbow+cycle
    print(m,total,len(seen),sorted(hist.items()),(2*rainbow+hist[1])/total,units)

# m=3. Generate all possible distinct-center layout failures as bitsets.
from itertools import permutations
m=3
worlds=list(product(permutations(range(3)),repeat=2))
def edge(x,y): return tuple(sorted((x,y)))
inc=Counter()
for i,(p,q) in enumerate(worlds):
    charge(9)
    for b in range(m):
        for e in combinations((p[b],3+b,6+q[b]),2): inc[e]|=1<<i
sites=[range(3*i,3*i+3) for i in range(3)]
bad=[]
for h in range(3):
    for x,y in permutations(sites[h],2):
        for a,c in product(sites[(h+1)%3],sites[(h+2)%3]):
            charge(1)
            bad.append((h,inc[edge(x,a)]|inc[edge(y,c)]))
cells=set()
for x in range(9):
    h=x//3
    for a in sites[(h+1)%3]:
        for b in sites[(h+2)%3]:
            charge(1)
            cells.add(inc[edge(x,a)]&inc[edge(x,b)])
            cells.add(inc[edge(x,a)]&~inc[edge(x,b)])
            cells.add(inc[edge(x,b)]&~inc[edge(x,a)])
# includes all first-answer cells forcing a pair and excluding another value.
for (a,u),(b,v) in combinations(bad,2):
    if a==b: continue
    charge(1)
    if (u&v).bit_count()<=8:
        charge(len(cells))
        assert all((u&v)&~cell for cell in cells)
print('different centers',len(cells),len(bad))
print('charged incl replay',2*units)
