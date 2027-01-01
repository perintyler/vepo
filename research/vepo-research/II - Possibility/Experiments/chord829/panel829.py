from width825 import cases,read,gc,json
from chord829 import solve,Direct,Budget
def run(key,args,r,s):
    z=Direct(*args,delay=8 if key in ['double','greedy',((16,0),5)] else 2)
    w=Budget()
    out=dict(key=key,d=r['d'],work=w)
    a,b=s['minimum'],r['small']
    first=(s['k'],a['bill'],a['ties'],frozenset(a['chosen']))
    last=(b['k'],b['value'],b['ties'],frozenset(b['ids']))
    try:
        f=solve(z,r['d'],[v for p,t,v in args[-1]],w,first,last)
        out.update(front=[list(row[:3]) for row in f],ids=[sorted(row[-1]) for row in f])
    except OverflowError as err:out['unknown']=str(err)
    return out
if __name__=='__main__':
    for (key,args),r,s,t in zip(cases(),read('width825'),read('bytes824'),read('spread828'),strict=True):
        assert json.loads(json.dumps(key))==r['key']==s['key']==t['key']
        gc.collect()
        out=run(key,args,r,s)
        print(json.dumps(out,sort_keys=True),flush=True)
        if 'front' in out:assert out['front']==t['front']
