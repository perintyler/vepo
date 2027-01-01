from main714 import *
from effect_prices import witness
from repair_rules import toggle,valid,holds
from attached_rules import TRUE
from collections import defaultdict

def pieces(args):
    family=EffectFamily(*args)
    z=family.diagram
    parts=sorted(factor(z,family.root,Work()),key=lambda n:z.top((n,0)))
    if sum(z.sizes[i] for i in parts)>512:raise OverflowError("size")
    return [[z.select((i,0),k) for k in range(z.sizes[i])] for i in parts],family.root[1]

def deviation(args,groups,offset,w):
    x=args[0]
    base=set().union(*(g[0][0] for g in groups))
    price=offset+sum(g[0][1] for g in groups)
    _,o,y,t=witness(*args,base,price)
    merge(w,t)
    w.charge('solve',1,512)
    patches=[]
    for g in groups:
        row=[(set(),set())]
        for d,f in g[1:]:
            target=(base-g[0][0])|d
            actual,u,v,t=witness(*args,target,price-g[0][1]+f)
            merge(w,t)
            w.charge('solve',1,512)
            w.charge('diff',2*len(x))
            row.append(({j for j in x if o[j]!=u[j]},{j for j in x if y[j]!=v[j]}))
        patches.append(row)
    return o,y,patches

def term(x,mask,full,q):
    conditions={}
    for t in q:
        i=abs(t)
        if i not in mask:
            if not holds(x,t):return None
            continue
        key,flip=mask[i]
        value=(full[key]^flip if holds(x,t) else flip)
        left=conditions.get(key,full[key])&value
        if not left:return None
        if left!=full[key]:conditions[key]=left
    return conditions
def verify(args,groups,offset,program,w):
    x,B,F,D,K=args
    o,y,patches=program
    full=[(1<<len(row))-1 for row in patches]
    assigned={}
    old,new={},{}
    changes={}
    for k,(row,g) in enumerate(zip(patches,groups,strict=True)):
        assert not any(row[0])
        for j,((a,b),(d,f)) in enumerate(zip(row,g,strict=True)):
            for i in a|b:
                if assigned.setdefault(i,k)!=k:return ('overlap',i,assigned[i],k)
            for s,m in [(a,old),(b,new),(d,changes)]:
                w.charge('updates',len(s))
                for i in s:
                    owner,bits=m.get(i,(k,0))
                    assert owner==k
                    m[i]=k,bits|1<<j
    constant=sum(o[i]!=y[i] for i in x if i not in assigned)
    for k,(row,g) in enumerate(zip(patches,groups)):
        ids={j for j,i in assigned.items() if i==k}
        fees=[sum((o[i]^(i in a))!=(y[i]^(i in b)) for i in ids)-f for (a,b),(d,f) in zip(row,g)]
        assert len(set(fees))==1
        constant+=fees[0]
    assert constant==offset
    for z,m,rows in [(o,old,B),(y,new,F)]:
        for r in sorted(rows):
            w.charge("clause",len(r))
            if term(z,m,full,[-i for i in r]) is not None:return ('violation',r)
    for q in D.values():
        w.charge('callers',2*len(q))
        if term(y,new,full,q)!=term(x,{},full,q):return ('caller',q)
    for j,(path,q,n) in enumerate(K):
        w.charge('label',3*len(q))
        start=term(x,{},full,q)
        if start!=term(o,old,full,q):return ('old',j)
        want=start
        if j in changes:
            k,bits=changes[j]
            take=bits if start is None else full[k]^bits
            want=({k:take} if take!=full[k] else {}) if take else None
        if term(y,new,full,q)!=want:return ('final',j)
    return ("ok",len(old),len(new),len(assigned),sum(x[i]!=o[i] for i in x))

def run(name,args):
    w=Work()
    groups,offset=pieces(args)
    program=deviation(args,groups,offset,w)
    result=verify(args,groups,offset,program,w)
    print('case',name,len(groups),result,dict(w))
    if result[0]!='ok':return
    x,B,F,D,K=args
    o,y,patches=program
    rng=Random(715)
    for it in range(12):
        sel=[len(g)-1 if not it else rng.randrange(len(g)) for g in groups]
        A=set().union(*(p[i][0] for p,i in zip(patches,sel)))
        C=set().union(*(p[i][1] for p,i in zip(patches,sel)))
        delta=set().union(*(g[i][0] for g,i in zip(groups,sel)))
        fee=offset+sum(g[i][1] for g,i in zip(groups,sel))
        obs={j:q for j,(path,q,n) in enumerate(K)}
        u,v=toggle(o,A),toggle(y,C)
        assert valid(u,B) and valid(v,F)
        assert labels(x,obs)==labels(u,obs)==labels(v,obs)^delta
        assert labels(u,D)==labels(v,D)
        assert sum(u[i]!=v[i] for i in x)==fee

if __name__=='__main__':
    for name in ['greedy','double']:run(name,data(name))
    ks=groups()
    for p,j,V,B,T,D,x,r in samples():run((p,j),(x,B,B|T,D,ks[p]))
