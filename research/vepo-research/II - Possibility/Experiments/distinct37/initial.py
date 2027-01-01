from collections import Counter
from itertools import combinations,product
import math
total=steps=0

def ruler(n):
    a=[0]
    while len(a)<n:
        d={i-j for i in a for j in a if i>j}
        t=a[-1]+1
        while any(t-i in d for i in a): t+=1
        a.append(t)
    if n==12: a=[0,2,6,24,29,40,43,55,68,75,76,85]
    assert len({i-j for i in a for j in a if i>j})==n*(n-1)//2
    return [2*n*v for v in a]

def reduce(n,edges):
    global total
    shifts=ruler(n)
    R=shifts[-1]
    h=2*n
    D=2*len(edges)+(n-2*len(edges))%h
    A=2*R+2
    B=3*R+3
    K=6*R+5
    marks={}
    for i in range(D-len(edges)):
        u=R+(i//h)*(2*R+h)+i%h
        marks[u]=0
        if i<len(edges):
            x,y=edges[i]
            marks[u+shifts[y]-shifts[x]]=1
    assert len(marks)==D
    P=((max(marks)+R+h)//h)*h
    assert min(marks)>=R and max(marks)<P-R and not P%h
    size=n*(K+4)+2*P-D
    if size>200000 or total+size>5000000: raise OverflowError(('symbols',size))
    total+=size
    prefix=[(b'0',b'0'*(1+A+s)) for s in shifts]
    suffix=[(b'0',b'0'*(1+B+R-s)) for s in shifts]
    center=[(b'0',b'1') if i not in marks else ((b'1' if marks[i] else b'0'),) for i in range(P)]
    # Attach each forced word to the previous binary choice.
    menus=[]
    for site in prefix+center+suffix:
        if len(site)==2: menus.append(site)
        else: menus[-1]=tuple(z+site[0] for z in menus[-1])
    assert all(x and y and x!=y for x,y in menus)
    assert sum(len(x)+len(y) for x,y in menus)==size
    return prefix,center,suffix,P+K+2*n,menus,size

def fixed(prefix,center,suffix,length):
    # Independent extraction of satisfying offsets from explicit inputs.
    n=len(prefix)
    P=len(center)
    extra=length-2*n-P
    vals=[len(y)-len(x) for x,y in prefix+suffix]
    assert sum(sorted(vals)[:3])>extra if len(vals)>=3 else True
    assert max(vals)<extra
    pairs=[(i,j) for i,j in combinations(range(2*n),2) if vals[i]+vals[j]==extra]
    assert pairs==[(i,n+i) for i in range(n)]
    offset=[n+vals[i] for i,j in pairs]
    end=max(offset)+P
    start=min(offset)
    cols=[[0,0] for i in range(end-start)]
    for i,d in enumerate(offset):
        for k in range(start,end):
            site=center[k-d] if d<=k<d+P else (b'0',)
            if len(site)==1: cols[k-start][site[0]==b'1']|=1<<i
    return Counter(map(tuple,cols))

def count(n,cols):
    global steps
    row={(1<<n)-1:1}
    nodes=work=0
    for (zero,one),k in sorted(cols.items(),key=lambda a:(-sum(z.bit_count() for z in a[0]),a[0])):
        fresh=Counter()
        for state,value in row.items():
            for ban,m in [(one,1),(zero,1),(zero|one,(1<<k)-2)]:
                alive=state&~ban
                if alive and m:
                    work+=1
                    steps+=1
                    if work>500000 or steps>3000000: raise OverflowError('work')
                    if alive not in fresh:
                        nodes+=1
                        if nodes>100000: raise OverflowError('nodes')
                    fresh[alive]+=value*m
        row=fresh
    return sum(row.values()),nodes,work

def test(n,edges):
    prefix,center,suffix,length,menus,size=reduce(n,edges)
    cols=fixed(prefix,center,suffix,length)
    z,nodes,work=count(n,cols)
    answer=(-z)%(2**n+1)+1
    direct=sum(all(not ((s>>u)&(s>>v)&1) for u,v in edges) for s in range(1<<n))
    assert direct==answer
    print(n,len(edges),size,len(menus),length,answer,z.bit_length(),len(cols),nodes,work)
    return menus,length,z

if __name__=='__main__':
    for n in range(1,5):
        e=list(combinations(range(n),2))
        for s in range(1<<len(e)):
            test(n,[v for j,v in enumerate(e) if s>>j&1])
    for n in (6,8,10,12):
        try: test(n,[(j,j+1) for j in range(n-1)]+[(0,n-1)])
        except OverflowError as e: print('abstain',n,e)
    test(8,[])
    test(8,list(combinations(range(8),2)))
    print('total',total,steps)
