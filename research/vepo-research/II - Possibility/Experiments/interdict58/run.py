from frame import *
from fault import search
dom,boxes,costs,order,validate,label=prepare(sys.argv[1])
keys=set(order)
def drop(dead):
    out=dom.copy()
    for p,b in dead: out[p]&=~b
    assert all(out.values())
    return out
def need(d):
    return {k for k in keys if d[k[0]]&k[1]}
def plan(good,dead):
    domain=drop(dead)
    paid={p:0 for p in dom}
    for p,b in keys-good-dead: paid[p]|=b
    work=Counter()
    try: f=optimize(domain,boxes,costs,paid,work,20,90)
    finally: print('optimistic solve',work,flush=True)
    verify(f,paid,costs,boxes)
    assert f[0][0]==12243
    q,minus,c,d=min((q,-v,c,d) for c,q,v,d in f if c<=D and v>=V)
    remaining=need(d)-good
    assert not remaining&dead and q==len(remaining)
    print('plan',q,-minus,c,'retains',len(need(d)&good),flush=True)
    return d,sorted(remaining)
def replay():
    good,dead=set(),set()
    for _ in range(6):
        d,proposal=plan(good,dead)
        for k in proposal:
            if label(k): good.add(k)
            else:
                dead.add(k)
                print('failure',len(good)+len(dead),k)
                break
        else:
            assert need(d)<=good and all(label(k) for k in good)
            validate(d)
            print('replay',len(good)+len(dead),len(good),len(dead),size(d),flush=True)
            return
    raise ValueError('replan limit')
meter=Counter()
def best(dead):
    domain=drop(dead)
    work=Counter()
    assert meter['calls']<1000
    ans=volume(domain,boxes,costs,work)
    work['calls']=1
    meter.update(work)
    assert meter['pairs']<=15000000 and meter['visits']<=4000000
    assert work['pairs']<=4000000 and work['visits']<=2000000 and work['profiles']<=200000 and work['retained']<=200000 and work['states']<=20000
    assert ans[0][0]==12243
    c,v,d=max(row for row in ans if row[0]<=D)
    assert valid(d,boxes) and price(d,costs)==c and size(d)==v and not need(d)&dead
    return v,d
def baseline():
    def eval_prefix(i):
        return best(keys-{k for k in order[:i] if label(k)})
    lo,hi=0,len(order)
    while hi-lo>1:
        mid=(hi+lo)//2
        if eval_prefix(mid)[0]>=V: hi=mid
        else: lo=mid
    cap,d=eval_prefix(hi)
    validate(d)
    print('stage',hi,eval_prefix(lo)[0],cap,meter,flush=True)
def adversary():
    chains=defaultdict(list)
    for k in sorted(keys):
        p,b=k
        profile=tuple(i for i,box in enumerate(boxes) if dict(box).get(p,0)&b)
        chains[p,profile].append(k)
    rows=[sorted(row,key=lambda k:(costs[k[0]][k[1].bit_length()-1],k)) for row in chains.values()]
    v,d=best(set())
    validate(d)
    print('all',v,len(need(d)),len(rows),Counter(map(len,rows)),flush=True)
    print('fixed worst 1',min(v//d[p].bit_count()*(d[p].bit_count()-1) for p,b in need(d)))
    floor=defaultdict(lambda:10**30)
    w=Counter()
    def support(dead):
        v,d=best(dead)
        floor[len(dead)]=min(floor[len(dead)],v)
        if v<V:
            print('cut',sorted(dead),v,flush=True)
            return None
        return need(d)
    try: got=search(support,rows,4,w)
    finally: print('visited',sorted(floor.items()),w,meter,flush=True)
    print('minimum',None if got is None else len(got))
if __name__=='__main__':
    replay()
    baseline()
    adversary()
