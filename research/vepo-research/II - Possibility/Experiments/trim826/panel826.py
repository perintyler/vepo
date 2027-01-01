from width825 import *
from trim826 import solve,unsupported

def run(key,args,r,a):
    assert json.loads(json.dumps(key))==r['key']==a['key']
    z=FactoredSpectrum(*args,delay=8 if key in ['double','greedy',((16,0),5)] else 2)
    q=Slice(z,r['d'])
    b=[v for p,t,v in args[-1]]
    prev=None
    for clip in [(r['W'],r['saved']),None]:
        w=Budget()
        out=dict(key=key,d=r['d'],clip=clip,work=w)
        try:
            front=solve(q,b,clip,w)
            items=[e[:3] for e in front]
            assert items[0]==(r['k0'],r['b0'],a['minimum']['ties'])
            L=r['small']
            assert items[-1]==(L['k'],L['value'],L['ties'])
            if prev:assert items==prev
            prev=items
            miss=unsupported(front)
            out.update(front=items,miss=miss,ids=[sorted(e[-1]) for e in front])
            if clip and key in ['double','greedy']:
                i=miss[0] if miss else len(front)//2
                k,v,n,y=front[i]
                bill,x,t,ctrl=witness(*args,y,r['d'])
                assert bill[1]==v and sum(x[j]!=t[j] for j in x)==r['d']
                out.update(i=i,bill=bill,check=ctrl)
        except OverflowError as err:out['unknown']=str(err)
        print(json.dumps(out,sort_keys=True),flush=True)
if __name__=='__main__':
    for (key,args),r,a in zip(cases(),read('width825'),read('bytes824'),strict=True):
        if key in ['double','greedy',((48,32),7)]:
            gc.collect()
            run(key,args,r,a)
