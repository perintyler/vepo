from ret573 import *

def trial(p,R,C,info,rules,J,alarms):
    w=Work()
    T=[soft(*p.chunks[j][2:4],True) for j in J]
    A=[row for t in T for row in t if row!=(TRUE,)]
    if simplify_units(C+A,w) is None:
        z=conflict(C,T,range(len(T)),w)
        for i in sorted(z):
            if i in z:
                e=conflict(C,T,sorted(z-{i}),w)
                if e is not None:z=e
        assert simplify_units(C+[c for i in z for c in T[i]],w) is None
        print('impossible',[(J[i],p.chunks[J[i]][:4]) for i in sorted(z)],dict(w))
        print('base',simplify_units(p.clauses+[c for i in z for c in T[i]],w) is None)
        return
    ans=solve(p,C+A)
    if ans is None:return
    U,k,x,count,fixed=ans
    if k==2:
        other=solve(p,C+A,True)
        if other:
            assert other[0]==U
            count+=other[3]
    head=Path(__file__).parent.parent/'contract572/both.log'
    assert sha256(head.read_bytes()).hexdigest()=='df018198a6b499ff29b3616a541ee0672cb8950bd70d4043ae68197510bd0a80'
    base=next(json.loads(line[5:])[0] for line in head.read_text().splitlines() if line.startswith('json '))
    F=p.chunks
    live=labels(F,x)
    assert all(live[j] for j in J)
    assert all(not live[j] or any(live[h] for h in H) for j,_,_,_,_,H,_ in rules)
    print('opt',(U-base)/p.a.total,k,count,'retained',sum(live[t[0]] for t in alarms))
    print('donors',[sum(b for i,(*_,b,v) in enumerate(F) if r.target[i]!=live[i]) for r in R])
    print('bits',[live[i] for i in [429,413,424,725,732,744]])
    full=lift(p.a.atlas,{i:x[i] for i in p.a.source},p.a.archive)
    image=observe(p.a.atlas.paths,p.a.atlas.materialize(full),Work())
    pred=Counter((p.chunks[j][0],t,tuple(path),arity) for j,rows in enumerate(info) if live[j] for t,path,arity in rows)
    got=Counter((src,t,path,arity) for src,rows in zip(image,read_inventory(list(image.values()),Work())) for t,path,arity in rows)
    print('image',len(image),sum(map(len,image.values())),fingerprint(image),sum(got.values()),sum((pred-got).values()),sum((got-pred).values()))
    print('formatter',check(p.projections,PATH,image))
    print('json',json.dumps([U,sorted(i if v else -i for i,v in x.items())]))
if __name__=='__main__':
    p,R,info,rules,C,alarms,J=info573()
    for keep in [[429,725],J]:
        print('keep',len(keep))
        trial(p,R,C,info,rules,keep,alarms)
