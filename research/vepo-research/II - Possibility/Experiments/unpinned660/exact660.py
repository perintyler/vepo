from unpack660 import *
def exact(p,V,F,T,D,G,prior,syntax):
    B=F|G if syntax else F
    w=Work()
    base=fixed(p)
    groups=blocks(p)
    for line in Path(__file__).with_name('extra.log').read_text().splitlines():
        if not line.startswith("witness "):continue
        pair,q,rs,m=json.loads(line[8:])
        if tuple(pair)!=p:continue
        x={i:bool(int(m,16)>>i&1) for i in V}
        assert valid(x,B) and set(q)<=labels(x,D)
        assert {r for r in T if not valid(x,[r])}==set(map(tuple,rs))
        if not refuted(sorted(B|T),[tuple(t for j in q for t in D[j])],w)[0]:
            print('unproved',p,syntax,q)
            return
        groups.append(list(map(tuple,rs)))
    U=set().union(*groups)
    assert U<=T-base and len(U)==sum(map(len,groups))
    full=Projection(V,sorted(B|T),D)
    for g in groups:
        if len(g)==1:base.update(g)
    groups=[g for g in groups if len(g)>1]
    U-=base
    conditions0=conditions(full,*joint(V,B|base,D,sorted(U),w),w)
    choices=[]
    for group in groups:
        other=U-set(group)
        choices.append([r for r in group if all(any(t<=other|{r} for t in terms) for terms in conditions0)])
    hits=[]
    for z in product(*choices):
        w.charge('checked',1,200000)
        if all(any(t<=set(z) for t in terms) for terms in conditions0):hits.append(z)
    print('solutions',p,syntax,len(base)+len(groups),len(hits),list(map(len,choices)),len(conditions0),dict(w))
    if not hits:
        for t in sorted(conditions0,key=lambda t:sorted(map(sorted,t))):print('condition',p,syntax,sorted(map(sorted,t)))
        return
    print('fixed',p,syntax,len(base)+sum(len(set(c))==1 for c in zip(*hits)),prod(map(len,choices))==len(hits),Counter(len((base|set(z))&prior) for z in hits))
    for i in [0,-1]:
        representative=Projection(V,sorted(B|base|set(hits[i])),D)
        assert not list(missed(full,representative,w)) and not list(missed(representative,full,w))
    print("family",json.dumps([p,syntax,sorted(base),choices]))
if __name__=='__main__':
    for args in docs():
        for syntax in [True,False]:exact(*args,syntax)
