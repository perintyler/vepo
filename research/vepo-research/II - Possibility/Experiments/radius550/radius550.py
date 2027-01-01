from refine549 import *
from fixed542 import bit
from itertools import product
from attached_inverse import invert
from byte_median import PATH
from median_format import check

def split(free,R,F):
    root={i:i for i in free}
    def get(i):
        while i!=root[i]:
            root[i]=root[root[i]]
            i=root[i]
        return i
    def join(c):
        S=sorted(free.intersection(map(abs,c)))
        for i in S[1:]:root[get(i)]=get(S[0])
    for c in R:join(c)
    for p,t,r,g,b,v in F:join((r,g))
    groups=defaultdict(set)
    rows=defaultdict(list)
    labels=defaultdict(list)
    for i in sorted(free):groups[get(i)].add(i)
    for c in R:rows[get(abs(c[0]))].append(c)
    for j,(_,_,r,g,_,_) in enumerate(F):
        vs=free.intersection([abs(r),abs(g)])
        labels[get(min(vs)) if vs else None].append(j)
    return [(groups[k],rows[k],labels[k]) for k in [None,*sorted(set(groups))]]

def family(a,C,T,W,F):
    w=Work()
    Q,v,n,y=refine(C,T,W,w)
    assert n==1
    K=C+[c for j,t in enumerate(T) if j not in y for c in t]
    pins,R=simplify_units(K,w)
    fixed={abs(i):i>0 for i in pins}
    free=(a.source|a.gates.keys())-fixed.keys()
    return fixed,R,split(free,R,F),y

def presence(x,r,g):return bit(x,r) and bit(x,g)

def local(components,F,fixed,donors,w):
    for V,R,L in components:
        if len(V)>16:raise OverflowError('component')
        w.charge('rows',1<<len(V),400000)
        order=sorted(V)
        X=[x for b in product([False,True],repeat=len(V)) for x in [dict(zip(order,b))]
           if all(satisfies(c,x) for c in R)]
        assert X
        w.charge('pairs',len(X)**2,4000000)
        w.charge('coordinates',(len(X)+len(donors)+len(X)**2)*len(L))
        def mask(x):
            return tuple(presence(x,F[j][2],F[j][3]) for j in L)
        def distance(s,t):
            return sum(F[j][4] for j,q,r in zip(L,s,t) if q!=r)
        M=[mask(fixed|x) for x in X]
        assert len(set(M))==len(M)
        rad=[]
        far=[]
        for s in M:
            r,k=max((distance(s,t),k) for k,t in enumerate(M))
            rad.append(r)
            far.append(k)
        left=rad.index(max(rad))
        center=rad.index(min(rad))
        best=[]
        for d in donors:
            cost=[distance(s,mask(d)) for s in M]
            best.append((min(cost),cost.count(min(cost)),X[cost.index(min(cost))]))
        yield len(X),max(rad),min(rad),rad.count(min(rad)),X[left],X[far[left]],X[center],best

def dist(F,x,y):
    return sum(b for p,t,r,g,b,v in F if presence(x,r,g)!=presence(y,r,g))

def build(a,x):
    full=lift(a.atlas,{i:x[i] for i in a.source},a.archive)
    return observe(a.atlas.paths,a.atlas.materialize(full),Work())

def main():
    a,F,C,T,W,base=problem()
    fixed,R,components,loss=family(a,C,T,W,F)
    print('shape',len(fixed),len(R),Counter(len(V) for V,B,L in components),[(len(V),len(B),len(L)) for V,B,L in components if len(V)>4])
    donors=[]
    for state in map(read_snapshot,REFS):
        image=observe(a.atlas.paths,state,Work())
        x,_=invert(a.atlas,image,a.source,a.rules,a.archive,Work())
        for i,r in a.gates.items():x[i]=satisfies(r,x)
        donors.append(x)
    w=Work()
    worlds=centers=1
    diameter=radius=0
    choices=[fixed.copy() for _ in range(5)]
    counts=[1,1]
    scores=[0,0]
    for n,d,r,k,x,y,z,opts in local(components,F,fixed,donors,w):
        worlds*=n
        centers*=k
        diameter+=d
        radius+=r
        for i,X in enumerate([x,y,z]):choices[i].update(X)
        for i,(v,h,A) in enumerate(opts):
            counts[i]*=h
            scores[i]+=v
            choices[3+i].update(A)
    assert worlds==5802633347659448442361885379843187471144828416175074273478574080
    assert dist(F,*choices[:2])==diameter
    assert all(dist(F,choices[3+i],D)==scores[i] for i,D in enumerate(donors))
    print('stats',diameter,radius,centers,scores,counts,dist(F,*choices[-2:]),dict(w))
    for j,x in enumerate(choices):
        assert all(satisfies(c,x) for c in C) and objective(F,a.total,x)==base+sum(W[i] for i in loss)
        image=build(a,x)
        print('candidate',j,len(image),sum(map(len,image.values())),fingerprint(image),[dist(F,x,d) for d in donors],check(variants(a),PATH,image))
if __name__=='__main__':main()
