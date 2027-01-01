from grow159 import *
def patterns(v,vecs,w):
    lines={(1,0,0),(0,1,0),(0,0,1)}
    lines.update(sub(v,y) for y in vecs if v!=y)
    # Enumerate an interior point of every side and its two infinitesimal offsets.
    for a in sorted(lines):
        points=set()
        for b in lines:
            w.charge('intersections',1)
            x=cross(a,b)
            if max(x)<=0:x=tuple(-z for z in x)
            if sum(x) and min(x)>=0:points.add(tuple(Fraction(z,sum(x)) for z in x))
        points=sorted(points)
        d=tuple(3*x-sum(a) for x in a)
        for x,y in zip(points,points[1:]):
            p=tuple(s+t for s,t in zip(x,y))
            for sign in [-1,1]:
                delta=tuple(sign*z for z in d)
                if any(s==0 and u<=0 for s,u in zip(p,delta)):continue
                w.charge('samples',1,200000)
                w.charge('forms',len(vecs))
                yield {v0:(dot(p,v0),dot(delta,v0)) for v0 in vecs}
def minimize(targets,w):
    F=list(targets)
    vecs={v for L in F for v in L}
    masks=set()
    for v in sorted(vecs):
        for value in patterns(v,vecs,w):
            z=value[v]
            assert all(value[u]!=z for u in vecs if u!=v)
            costs=[max(value[u] for u in L) for L in F]
            if z==min(costs):masks.add(sum(1<<j for j,y in enumerate(costs) if y==z))
    assert masks
    mandatory=unite(m for m in masks if m.bit_count()==1)
    for size in range(len(F)+1):
        for more in combinations([i for i in range(len(F)) if not mandatory>>i&1],size):
            w.charge('trials',1,2000000)
            subset=mandatory|sum(1<<i for i in more)
            if all(m&subset for m in masks):
                return sorted(masks),[L for i,L in enumerate(F) if subset>>i&1]
def run():
    files={t:f for t,f,_ in corpus()}
    W=json.loads((E/'weights.json').read_bytes())
    for t,G,r,P,opts in instances():
        if t not in ['604','021','126','216','192']:continue
        w=Work()
        if t=='192':
            success,targets=grow(G,opts,w)
            assert success
            targets=compress(targets,keep,w)
        elif t in ['126','216']:
            targets=solve_paths(G,w)
        else:
            H=[expand(g) for g in G]
            targets={tuple(front(G,q)):q for q in opts[:2]}
            assert Cover(H,P,w).prove(cores(H[0])[2],targets)
        masks,menu=minimize(targets,w)
        print(t,'size',len(menu),'of',len(targets),masks,menu,dict(w),flush=True)
        groups=Groups(r['paths'],r['rules'])
        f=files[t]
        for h,Wt in zip(G,[[1]*len(f.a),W[t+'-client'],W[t+'-log']]):
            a,b=[[m for m,v in zip(rr,Wt,strict=True) for _ in range(v)] for rr in (f.a,f.b)]
            for L,q in targets.items():
                assert tuple(front(G,q))==L
                groups.realize([i.bit_length()-1 for i in q],a,b,curve(h,q))
        for L in menu:print(t,L,[j.bit_length()-1 for j in targets[L]])
if __name__=='__main__':run()
