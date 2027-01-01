from panel827 import run,read,cases,json,gc
from fractions import Fraction
from effect_prices import witness

def verify(f):
    if len(f)**2>2000000:raise OverflowError
    assert all(u[0]<v[0] and u[1]>v[1] for u,v in zip(f,f[1:]))
    miss=[];flat=[]
    for i,(k,b,n) in enumerate(f):
        low=max((Fraction(b-v,j-k) for j,v,c in f if j>k),default=0)
        high=min((Fraction(v-b,k-j) for j,v,c in f if j<k),default=low+1)
        if low>high:miss.append(i)
        elif low==high:flat.append(i)
    return miss,flat
if __name__=='__main__':
    prior=read('dual827')
    checked=False
    for (key,args),r,s in zip(cases(),read('width825'),read('bytes824'),strict=True):
        assert json.loads(json.dumps(key))==r['key']==s['key']
        gc.collect()
        a=next((u for u in prior if u['key']==r['key']),None)
        old=a is not None
        if not old:a=run(key,args,r['d'])
        a['prior']=old
        a['base']=r['small']['work'].get('block',0)
        w=a['work']
        assert w['kmin']==r['k0']
        a.update(gap=r['b0']-w['estimate'],bottom=r['small']['value']-w['lower'])
        assert a['gap']>=0 and a['bottom']>=0
        if 'unknown' not in a:
            f=a['front']
            assert f[0]==[r['k0'],r['b0'],s['minimum']['ties']]
            assert f[-1]==[r['small'][j] for j in ['k','value','ties']]
            miss,flat=verify(f)
            assert miss==a['miss']
            h=len(f)-len(miss)-len(flat)
            a.update(flat=flat,h=h,calls=max(2,2*h-1))
            if not checked and not old and miss:
                i=miss[0]
                bill,x,y,work=witness(*args,frozenset(a['ids'][i]),r['d'])
                assert bill[1]==f[i][1] and sum(x[j]!=y[j] for j in x)==r['d']
                a.update(bill=bill,audit=work)
                checked=True
        print(json.dumps(a,sort_keys=True),flush=True)
