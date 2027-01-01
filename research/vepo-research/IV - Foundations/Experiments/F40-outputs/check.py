"""Polynomial certificate checks. Artificial labels for counting, no native observer."""
from itertools import combinations,combinations_with_replacement,product
from collections import Counter

if not __debug__:raise RuntimeError
c=Counter(reserve=5000)
def tick(key,n=1):
    if c.total()+n>155000:raise RuntimeError("guard")
    c[key]+=n

def menu(R,p):
    gaps=[("0","00")]*R
    out=gaps[:]
    for i,a in enumerate(p):
        if a!="?":continue
        left="1" if i and p[i-1]=="1" else ""
        right="" if i+1==len(p) or p[i+1]=="?" else p[i+1]
        assert not (left and right)
        out.append((left+"0"+right,left+"11"+right))
    out.extend(gaps)
    out[-1]=tuple(w+"1" for w in out[-1])
    width=len(out)
    target=sum(len(b) for a,b in out)+width
    out.extend([("0","00")]*width)
    assert all(1<=len(a)==len(b)-1<=2 for a,b in out)
    return out,target

def direct(R,p):
    raw=set()
    for x,y in product(range(R+1),repeat=2):
        for bits in product("01",repeat=p.count("?")):
            tick("raw")
            it=iter(bits)
            raw.add("0"*(R+x)+"".join(next(it) if v=="?" else v for v in p)+"0"*(R+y))
    menus,target=menu(R,p)
    half=len(menus)//2
    achieved=set()
    for word in product(*menus[:half]):
        tick("before")
        prefix="".join(word)
        for zeros in range(half,2*half+1):
            tick("slack")
            if len(prefix)+zeros==target: achieved.add(prefix+"0"*zeros)
    encoded=set()
    for w in raw:
        v=w.replace("1","11")+"1"
        encoded.add(v+"0"*(target-len(v)))
    assert achieved==encoded and len(raw)==len(achieved)
    print("direct",R,p,len(raw),target)
    return len(raw)

def shapes(allowed):
    rest=sorted(allowed)
    todo=[(0,)]
    out=Counter()
    while todo:
        tick("shape")
        s=todo.pop()
        out[len(s),s[-1]]+=1
        for x in rest:
            tick("distance")
            if x>s[-1] and all(x-y in allowed for y in s):todo.append(s+(x,))
    return out

def union(R,P,D,allowed):
    return sum((-1)**(k+1)*count*(R-s+1)**2*(1<<(P-s-k*D))
               for (k,s),count in shapes(allowed).items())

for R,p,D in [(1,"???",0),(2,"??0?1??",2),(2,"???0?1???",2)]:
    assert direct(R,p)==union(R,len(p),D,{1})

def recover(a,edges):
    n=len(a)
    assert a[0]==0
    sums=[sum(s) for s in combinations_with_replacement(a,3)]
    assert len(set(sums))==len(sums)
    g=3
    while (1<<(g-1))<=(1<<(n+1))*(g*a[-1]+1)**2:g+=1
    R=g*a[-1]
    S={1}|{g*(a[j]-a[i]) for i,j in edges}
    D=g*((2*R)//g+1)
    P=g*((2*D+5)*(R+4)//g+1)
    Z=union(R,P,D,S)
    rem=Z+(R**2<<(P-1-2*D))-((R+1)**2<<(P-D))
    recovered=1+n
    for k in range(2,n+1):
        for s in range(g,R+1,g):
            tick("digit")
            exponent=P-s-k*D
            # Smaller signed coefficients can require a borrow. Round to nearest.
            v=((rem+(1<<(exponent-1)))>>exponent) % (1<<g)
            if v>=1<<(g-1):v-=1<<g
            factor=(-1)**(k+1)*(R-s+1)**2*(1 if k==2 else 2)
            assert v%factor==0 and v//factor>=0
            recovered+=v//factor
    return recovered

for n in range(2,5):
    labels=[0,1,4,13][:n]
    pairs=list(combinations(range(n),2))
    cases=0
    for mask in range(1<<len(pairs)):
        tick("graph")
        edges={p for i,p in enumerate(pairs) if mask>>i&1}
        correct=0
        for size in range(n+1):
            for vertices in combinations(range(n),size):
                tick("subset")
                correct+=all(e in edges for e in combinations(vertices,2))
        assert recover(labels,edges)==correct
        cases+=1
    print("graphs",n,cases)

# Ruler 0,1,3. Edges (0,1),(1,3). Distances 1,2,3 unique, no source triangle.
assert shapes({1,10,20})[3,20]==1
print("false triangle",shapes({1,10,20})[3,20])
print(c,c.total())

