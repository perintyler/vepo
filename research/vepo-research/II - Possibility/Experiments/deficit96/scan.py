from ctrl import *
d,g,r,p,H,E,F=load()
_,_,_,a,*_=json.loads((base/'simul92/pred.json').read_bytes())
def bset(v):return sum(map(bit,v))
U=(1<<d.n)-1
x0=U^bset([15,23,76,77,79,81,94,96,101,105,106,107,110,111,116,120,122,132,134,135,136,148])
M=bset([104,121,133])
counts=Counter()
def sub(m):
    z=m
    while True:
        yield z
        if not z:break
        z=(z-1)&m
def reach_mask(root,x,free=0,possible=False):
    q=[root]
    seen={root}
    mask=0
    while q:
        u=q.pop()
        counts['edges']+=len(g[u])
        if counts['edges']>8000000:raise OverflowError
        mask|=r[u][1]
        for v,t in g[u]:
            if v not in seen and (not t or (possible if bit(abs(t))&free else bool(x&bit(abs(t)))==(t>0))):
                seen.add(v)
                q.append(v)
    return mask
def restrict(v,x,S):
    if v<=1:return v
    j,l,h=d.node[v]
    if bit(j)&S:return restrict(h if x&bit(j) else l,x,S)
    return d.mk(j,restrict(l,x,S),restrict(h,x,S))
def evaluate(i,y):
    A=d.value(y,a)
    B=reach_mask(i,y)
    S=A&B
    print('widths',A.bit_count(),B.bit_count(),'B extra',labels(B&~A),'A extra',labels(A&~B))
    high=sum(1<<i for i,v in enumerate(a) if restrict(v,y,S))
    print('high A extras',labels(high&~S))
    if (high&~S).bit_count()>12:return
    traces=set()
    for t in sub(high&~S):
        z=(y&S)|t
        v=d.value(z,a)
        traces.add((v,z&v))
    conf=set()
    for t in sub(M):
        z=(y&~M)|t
        v=reach_mask(i,z)
        print('case',labels(t),'dropped',labels(B&~v),'new',labels(v&~B))
        if not S&~v:conf.add((v,z&v))
    print('intersection',len(traces),'confined',len(conf))
if __name__=='__main__':
    for y in (x0,x0^bit(86)):evaluate(2206,y)
    print(counts,d.stats())
