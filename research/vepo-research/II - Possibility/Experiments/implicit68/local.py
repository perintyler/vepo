from messages import *
import math
def restrict(members,rules,terms,seq,allowed,anchor,low,w):
    local={b:m for b,m in members.items() if b&allowed}
    ts=Counter({0:-low})
    for m,c in terms.items():
        if not m&~allowed&~anchor: ts[m&allowed]+=c
    rs=[]
    for clause in rules:
        if any(not allowed&idx(abs(v)) and bool(anchor&idx(abs(v)))==(v>0) for v in clause): continue
        left=tuple(v for v in clause if allowed&idx(abs(v)))
        assert left
        rs.append(left)
    w['restrict']+=len(terms)+len(rules)+len(seq)
    assert w['restrict']<=2000000
    solver=Solver()
    root=solver.solve(local,rs,{m:c for m,c in ts.items() if c},[b for b in seq if b&allowed])
    w.update(solver.work)
    assert w['rows']<=100000 and w['coeff']<=300000 and w['pairs']<=5000000
    assert min(root.poly)==0
    return root

def build(frames,owner,original,low,data,reference,K,w):
    members,rules,terms,seq=frames
    lab=partition(original,owner,low,data,K)
    groups={p:0 for p in sorted(set(lab.values()))}
    frozen=0
    for b,m in members.items():
        clusters={lab[owner[x]] for x in bits(m)}
        if len(clusters)==1: groups[clusters.pop()]|=b
        else: frozen|=m
    anchor=sum(b for b,m in members.items() if reference&m)
    roots={p:restrict(members,rules,terms,seq,v,anchor,low,w) for p,v in groups.items()}
    return roots,frozen&reference,lab

def solve(roots,K,w):
    coeff={0:1}
    front={0:(1,())}
    for p,node in roots.items():
        row=sorted((d,n) for d,n in node.poly.items() if d<=K)
        new=Counter()
        for x,u in coeff.items():
            for y,v in row:
                if x+y<=K: new[x+y]+=u*v
        coeff=new
        total=0
        out={}
        w['knapsack']+=len(front)*len(row)
        assert w['knapsack']<=2000000
        for y,n in row:
            total+=n
            for x,(v,chosen) in front.items():
                if x+y<=K and v*total>out.get(x+y,(0,))[0]:
                    out[x+y]=v*total,chosen+(y,)
        front=out
    return coeff,front

def greedy(roots,K):
    price={p:0 for p in roots}
    sizes={p:r.poly[0] for p,r in roots.items()}
    while True:
        best=None
        for p,r in roots.items():
            total=0
            for c,n in sorted(r.poly.items()):
                total+=n
                if 0<c-price[p]<=K:
                    key=(math.log(total/sizes[p])/(c-price[p]),p,c,total)
                    if best is None or key>best: best=key
        if not best: return math.prod(sizes.values())
        _,p,c,n=best
        K-=c-price[p]
        price[p]=c
        sizes[p]=n

def unpack(roots,base,caps,position):
    mask=base
    value=0
    for r,k in zip(roots.values(),caps,strict=True):
        n=sum(v for c,v in r.poly.items() if c<=k)
        position,rank=divmod(position,n)
        for c,v in sorted(r.poly.items()):
            if rank<v:
                value+=c
                mask|=read(r,c,rank)
                break
            rank-=v
    assert position==0
    return mask,value
