from pilot549 import *
from functools import cache
from math import prod

def hit(cores,W,w):
    # Disjoint variable components factor. Positive weights exclude unused losses.
    @cache
    def visit(Q):
        w.charge('states',1,400000)
        if not Q:return 0,1,()
        if not Q[0]:return 0,0,()
        incident=defaultdict(list)
        for j,c in enumerate(Q):
            w.charge('literals',len(c))
            for i in c:incident[i].append(j)
        remain=set(range(len(Q)))
        components=[]
        while remain:
            todo=[min(remain)]
            remain.remove(todo[0])
            for j in todo:
                for i in Q[j]:
                    for k in incident[i]:
                        if k in remain:remain.remove(k);todo.append(k)
            components.append(tuple(Q[j] for j in sorted(todo)))
        if len(components)>1:
            z=[visit(c) for c in components]
            return sum(v for v,k,y in z),prod(k for v,k,y in z),tuple(sorted(i for v,k,y in z for i in y))
        if len(Q)==1:
            v=min(W[i] for i in Q[0])
            opts=[i for i in Q[0] if W[i]==v]
            return v,len(opts),(opts[0],)
        i=min(incident,key=lambda i:(-len(incident[i]),W[i],i))
        v,n,y=visit(tuple(c for c in Q if i not in c))
        v+=W[i]
        if (i,) in Q:return v,n,tuple(sorted(y+(i,)))
        b,k,z=visit(tuple(sorted({tuple(j for j in c if j!=i) for c in Q})))
        if b<v:return b,k,z
        return v,n+(k if v==b else 0),tuple(sorted(y+(i,)))
    result=visit(tuple(sorted(tuple(sorted(c)) for c in cores)))
    visit.cache_clear()
    return result

def refine(C,T,W,w):
    groups=discover(C,T,list(range(len(T))),w)
    for iteration in range(251):
        v,n,y=hit(groups,W,w)
        S=set(y)
        unpaid=[j for j in range(len(T)) if j not in S]
        z=conflict(C,T,unpaid,w)
        if z is None:
            for group in groups:
                assert S.intersection(group)
                assert simplify_units(C+[c for j in group for c in T[j]],w) is None
            assert sum(W[j] for j in y)==v
            return groups,v,n,y
        for i in sorted(z):
            if i in z:
                small=conflict(C,T,sorted(z-{i}),w)
                if small is not None:z=small
        assert z and not z.intersection(S)
        groups.append(sorted(z))
    raise OverflowError('conflicts')

def extensions(M,C,T,y,w):
    K=C+[c for j,t in enumerate(T) if j not in y for c in t]
    pins,R=simplify_units(K,w)
    fixed={abs(i):i>0 for i in pins}
    free=set(M)-fixed.keys()
    graph={i:set() for i in free}
    for c in R:
        S=set(map(abs,c))
        for i in S:graph[i].update(S-{i})
    o,_=min_fill(graph,w)
    I=compile_index(free,R,o,w)
    return fixed,I

def main():
    a,F,C,T,W,base=problem()
    w=Work()
    groups,v,n,y=refine(C,T,W,w)
    print('bound',(base+v)/a.total,n,y,len(groups),groups[17:])
    print('numerator',base+v)
    fixed,I=extensions(a.source|a.gates.keys(),C,T,y,w)
    print('count',I[0],dict(w))
    if I[0]:
        x=fixed|address(I,0,w)
        assert objective(F,a.total,x)==base+v and all(satisfies(c,x) for c in C)
        full=lift(a.atlas,{i:x[i] for i in a.source},a.archive)
        image=observe(a.atlas.paths,a.atlas.materialize(full),Work())
        k=a.rank(image)
        assert a.select(k)==(image,full)
        print('image',len(image),sum(map(len,image.values())),fingerprint(image),k)
        from median_format import check
        from byte_median import PATH
        print('formatter',check(variants(a),PATH,image))
        print('fixed',len(fixed))
        print('model_json',json.dumps([i if x[i] else -i for i in sorted(x)]))
if __name__=='__main__':main()
