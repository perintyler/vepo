from unit814 import *
from factored_spectrum import FactoredSpectrum
from factored_query import Slice
from marginals803 import conditional
from effect_prices import witness
def trial(key,args,r):
    d=r['d'];w=Budget();v=Budget()
    out=dict(key=key,d=d,mm=w,extrema=v)
    try:
        z=FactoredSpectrum(*args,delay=8 if key in ['double','greedy'] else 2)
        q=Slice(z,d)
        prices=[1]*z.size
        a=q.minimize(prices,Budget())
        out.update(k=a.cost,n=a.count,active=sorted(a.changes))
        if 'n' in r:assert r['n']==a.count and r['v']==a.cost
        ans,pairs=conditional(q,prices,w)
        assert ans==(a.cost,a.count)
        ids={j for j,(low,high) in enumerate(pairs) if low and high and low[0]==high[0]}
        out.update(ids=sorted(ids),m=len(ids))
        del z,q,pairs
        gc.collect()
        if key in ['double','greedy']:
            bill,old,new,ctrl=witness(*args,a.changes,d)
            assert sum(old[i]!=new[i] for i in old)==d
            out.update(bill=bill,direct=ctrl)
        t=solve(args,a.changes,ids,v)
        n,lo,b,hi,s=t[a.cost]
        assert lo<=d<=hi and n>=a.count
        if lo==d:assert a.count==b
        if hi==d:assert a.count==s
        assert (lo==hi)==(n==a.count)
        out.update(total=sum(p[0] for p in t.values()),card=n,lo=lo,hi=hi,left=b,right=s)
    except OverflowError as e:out['unknown']=str(e)
    print(json.dumps(out,sort_keys=True))
if __name__=='__main__':
    rr=[r for r in read('transfer806/panel.log') if r['price']=='unit']
    for key,args in cases():
        for r in rr:
            if r['key']==json.loads(json.dumps(key)):
                gc.collect()
                trial(key,args,r)
