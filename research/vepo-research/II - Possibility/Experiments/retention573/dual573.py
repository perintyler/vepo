from probe573 import *
from overlap_cover import hit
def run():
    p,R,info,rules,C,alarms,J=info573()
    V=p.a.source|p.a.gates.keys()
    K=p.chunks
    n=p.a.total
    keep=[soft(*p.chunks[j][2:4],True) for j in J]
    A=C+[c for item in keep for c in item if c!=(TRUE,)]
    assert all(satisfies(c,don) for don in [donor(p,p.new)] for c in A)
    T=[soft(r,g,2*v>n) for _,_,r,g,b,v in K if 2*v!=n]
    W=[b*abs(2*v-n) for *_,b,v in K if 2*v!=n]
    base=sum(b*min(v,n-v) for *_,b,v in K)
    w=Work()
    Q,v0,k,y=refine(A,T,W,w)
    print('first',dict(w))
    w=Work()
    for iteration in range(20):
        v,k,y=hit(Q,W,w)
        print('bound',iteration,len(Q),k,(base+v)/n,(v-v0)/n)
        assert k in [1,2]
        choices=[y]
        if k==2:
            W2=[u*(1+len(W))+int(j in y) for j,u in enumerate(W)]
            _,ways,Y=hit(Q,W2,w)
            assert ways==1 and set(Y)!=set(y) and sum(W[i] for i in Y)==v
            choices.append(Y)
        total=0
        for paid in choices:
            U=set(range(len(T)))-set(paid)
            z=conflict(A,T,sorted(U),w)
            split=None
            if z is None:
                fixed,I=extensions(V,A,T,paid,w)
                if I[0]:
                    total+=I[0]
                    x=fixed|address(I,0,w)
                    assert all(satisfies(c,x) for c in A)
                    live=labels(K,x)
                    assert all(live[j] for j in J)
                    assert sum(b*(n-u if a else u) for (*_,b,u),a in zip(K,live))==base+v
                    continue
                split=failed(A,[T[i] for i in sorted(U)],w)
                assert split
            def why(S):
                if split is None:return conflict(A,T,sorted(S),w)
                a=conflict(A+[(split,)],T,sorted(S),w)
                if a is None:return None
                b=conflict(A+[(-split,)],T,sorted(S),w)
                if b is None:return None
                return a|b
            z=why(U)
            for i in sorted(z):
                if i in z:
                    e=why(z-{i})
                    if e is not None:z=e
            assert z and not z.intersection(paid)
            for rows in ([A] if split is None else [A+[(split,)],A+[(-split,)]]):
                assert simplify_units(rows+[c for i in z for c in T[i]],w) is None
            print('cut',split,sorted(z))
            Q.append(sorted(z))
            break
        else:
            assert total
            print('exact',total,dict(w))
            full=lift(p.a.atlas,{i:x[i] for i in p.a.source},p.a.archive)
            image=observe(p.a.atlas.paths,p.a.atlas.materialize(full),Work())
            pred=Counter((p.chunks[j][0],t,tuple(path),arity) for j,rows in enumerate(info) if live[j] for t,path,arity in rows)
            got=Counter((src,t,path,arity) for src,rows in zip(image,read_inventory(list(image.values()),Work())) for t,path,arity in rows)
            print('image',len(image),sum(map(len,image.values())),fingerprint(image),sum(got.values()),sum((pred-got).values()),sum((got-pred).values()))
            print('donors',[sum(b for i,(*_,b,u) in enumerate(K) if r.target[i]!=live[i]) for r in R])
            print('formatter',check(p.projections,PATH,image))
            print('json',json.dumps([base+v,total,sorted(i if b else -i for i,b in x.items())]))
            return
    raise OverflowError
if __name__=='__main__':run()
