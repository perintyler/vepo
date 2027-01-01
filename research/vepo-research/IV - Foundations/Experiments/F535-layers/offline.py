from itertools import product
units=3**12+2**12*12+2**10*12+10000
assert units<=750000
def build(n,relations):
    down=[1<<i for i in range(n)]
    for x,y in relations:
        down[y]|=1<<x
    for k in range(n):
        for i in range(n):
            if down[i]>>k&1: down[i]|=down[k]
    return down
def cost(down,X,Y):
    n=len(down)
    up=[sum(1<<j for j,z in enumerate(down) if z>>i&1) for i in range(n)]
    def union(s,nb):
        w=0
        for i in s:w|=nb[i]
        return w
    top=(1<<n)-1
    best=0
    first=[(0,i) for i in X]+[(1,i) for i in Y]
    for bits in product((0,1),repeat=len(first)):
        A,B=set(),set()
        for (side,i),z in zip(first,bits):
            if z:(A,B)[side].add(i)
        if union(A,down)&sum(1<<i for i in B):continue
        x=top^sum(1<<i for i in X)
        y=top^sum(1<<i for i in Y)
        p=union(B,up)&x
        q=union(A,down)&y
        x^=p
        y^=q
        left=p.bit_count()+sum(bool(x>>i&1 and down[i]&y) for i in range(n))
        right=q.bit_count()+sum(bool(y>>i&1 and up[i]&x) for i in range(n))
        best=max(best,len(first)+left+right)
    return best
# x=0,1 b=2 j=3 i=4 t=5 y=6,7 p=8,9 q=10,11
d=build(12,[(0,2),(1,2),(2,3),(3,4),(4,5),(5,6),(5,7),(2,8),(2,9),(10,5),(11,5)])
print(d)
print('crossed',cost(d,[4,6,7,8,9],[0,1,3,10,11]))
w=build(6,[(0,1),(1,2),(2,3),(4,5),(5,3)])
print('swap',cost(w,[1,2],[4,5]),cost(w,[1,3],[4,5]))
def width(a):
    n=len(a)
    mat={}
    def add(i,seen):
        for j in range(n):
            if i!=j and a[i]>>j&1 and j not in seen:
                seen.add(j)
                if j not in mat or add(mat[j],seen):
                    mat[j]=i
                    return True
        return False
    return n-sum(add(i,set()) for i in range(n))
print("ordinary",width(d))
ideals=[s for s in range(4096) if all(not s>>i&1 or s&v==v for i,v in enumerate(d))]
assert len(ideals)<=100
def layers():
    for l in ideals:
        for m in ideals:
            if l&m==l:
                yield width([1<<i | (v & (0 if l>>i&1 else l if m>>i&1 else m))
                             for i,v in enumerate(d)]),l,m
print("ideals",len(ideals),"best layers",min(layers()))
print('units',units)
