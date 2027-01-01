from panel824 import cases,read,json,gc
from factored_spectrum import FactoredProof
from edit_frontier import frontier,supported
from effect_spectrum import Budget
def run(key,args,d):
    z=FactoredProof(*args,delay=8 if key in ['double','greedy',((16,0),5)] else 2)
    w=Budget()
    a=frontier(z,d,[b for p,t,b in args[-1]],w)
    s=supported(a)
    return dict(key=key,d=d,work=w,front=[list(r[:3]) for r in a],miss=[i for i in range(len(a)) if i not in s])
for (key,args),r in zip(cases(),read('secant831'),strict=True):
    assert json.loads(json.dumps(key))==r['key']
    gc.collect()
    out=run(key,args,r['d'])
    print(json.dumps(out,sort_keys=True),flush=True)
    assert out['front']==r['front'] and out['miss']==r['miss']
