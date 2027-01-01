from price897 import *
from route_address import realize
from route_packets import compact
from strict886 import forecast
E=Path(__file__).parent

def flags(z):
    p,n,l,h,b=z
    return n-l-h+b,l-b,h-b,b

def choose(index,T,rank,out):
    w=out.setdefault('choose',Budget())
    c,e=index.circuits
    def split(X,Y,d,f,k,z):
        for i in range(max(0,d-len(Y)+1),min(len(X),d+1)):
            w.charge('split',1)
            x,y=X[i],Y[d-i]
            if not x or not y or x[0]+y[0]!=z[0]:continue
            for u,n in enumerate(flags(x)):
                if not n:continue
                for v,m in enumerate(flags(y)):
                    w.charge('pair',1)
                    if (u&v)!=f or not canonical(u,v):continue
                    if k<n*m:return (i,u,k//m),(d-i,v,k%m)
                    k-=n*m
        raise ValueError('missing split')

    def unpad(a,g,d,f,k):
        extra=T.width(g)-T.width(a)
        if not extra:
            assert a==g
            return d,f,k
        x=T.values[a]
        y=T.values[T.pool['slack',extra]]
        return split(x,y,d,f,k,T.values[g][d])[0]

    assert 0<=rank<T.result[1]
    q=rank
    for flag,n in enumerate(flags(T.result)):
        if q<n:break
        q-=n
    todo=[(c.root,e.root,*unpad(T.root,T.output,T.degree,flag,q))]
    signs=set()
    paid=[0,0]
    while todo:
        w.charge('visit',1)
        l,r,d,f,k=todo.pop()
        p=l.proof
        a,_=T.answers[p]
        z=T.values[a][d]
        assert 0<=k<flags(z)[f]
        paid[0]+=l.shift;paid[1]+=r.shift
        if p==0:
            assert (d,f,k)==(0,3,0)
            continue
        op,x,y,left=c.proofs[p]
        _,u,v,right=e.proofs[p]
        paid[0]-=left;paid[1]-=right
        if op=='lit':
            assert y not in signs and -y not in signs
            signs.add(y)
            todo.append((x,u,d,f,k))
        elif op=='mul':
            X,Y=[T.values[T.answers[b.proof][0]] for b in (x,y)]
            first,last=split(X,Y,d,f,k,z)
            todo.extend([(x,u,*first),(y,v,*last)])
        else:
            for (g,start,fee),i,j in zip(T.trace[p],[x,y],[u,v]):
                if not 0<=d-start<=T.width(g):continue
                row=T.values[g][d-start]
                if row is None or row[0]+fee!=z[0]:continue
                n=flags(row)[f]
                if k<n:
                    todo.append((i,j,*unpad(T.answers[i.proof][0],g,d-start,f,k)))
                    break
                k-=n
            else:raise ValueError('missing add')
    active=index.donor^index.forward._expand(signs)
    index.accept(active,w)
    assert all(x<=y for x,y in zip(paid,index.bounds))
    assert sum(paid)<=index.distance
    out.update(rank=rank,active=sorted(active),lo=paid[0],hi=index.distance-paid[1])
    return frozenset(active)

def run(z,tag,idx,route,K,prior,r):
    prices,origin=formula_price(tag,K,idx)
    w=r['work']=Budget()
    t=Table(idx,K,prices,origin,w)
    assert list(t.result)==prior[tag]['answer']
    r['answer']=t.result
    a,c=route.start,route.end
    sset=set()
    for rank in sorted({0,t.result[1]//2,t.result[1]-1}):
        s=dict(stage='choice')
        r.setdefault('samples',[]).append(s)
        active=choose(idx,t,rank,s)
        assert active not in sset
        sset.add(active)
        assert sum(prices[j] for j in active^origin)==t.result[0]
        s['stage']='witness'
        d=idx.distance
        mid=realize(a,c,route.rows,K,d//2,(d+1)//2,idx.order,idx.rep,active,s['lo'],s['hi'],s)
        w=s['work']=Budget()
        s.update(stage='route',selected=sorted(i for i in mid if mid[i]))
        steps,split=route.expand(mid,w)
        steps,split,s['packing']=compact(route,mid,steps,split,w)
        assert max(map(len,steps))==route.cap
        s.update(steps=steps,split=split,forecast=forecast(a,K,steps,w),stage='done')

if __name__=='__main__':
    key=int(sys.argv[1])
    z=next(s for s in map(json.loads,(E.parent/'buffer881/data.log').read_text().splitlines()) if s['key']==key)
    prior=next(s for s in map(json.loads,(E.parent/'price897/main.log').read_text().splitlines()) if s['key']==key)
    idx,route,K,r=setup(z)
    r['cuts']=sorted(route.cuts)
    for c in idx.circuits:c.values.clear()
    for tag in ('zero','size','old'):
        gc.collect()
        result=r[tag]={}
        try:run(z,tag,idx,route,K,prior,result)
        except (ValueError,OverflowError,RuntimeError) as exc:
            result.update(error=str(exc))
            if 'memory' in str(exc):break
    print(json.dumps(r,sort_keys=True))
