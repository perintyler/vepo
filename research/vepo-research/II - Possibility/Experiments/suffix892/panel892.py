from suffix892 import *
key=int(sys.argv[1])
z,_,_,_,_,a,b=next(s for s in specs() if s[0]['key']==key)
r=dict(key=key)
ref=next(o for o in map(json.loads,(E.parent/'bisect891/main.log').read_text().splitlines()) if o['key']==key and o['tag']=='path')
def main():
    w=r['work']=Budget()
    r['stage']='compile'
    route,K=prepare(z,w)
    A,C=route.start,route.end
    d=sum(A[i]!=C[i] for i in A)
    r.update(distance=d,peak=route.cap,cuts=sorted(route.cuts),stage='rank')
    index=Index(A,C,route.rows,K,d//2,(d+1)//2,r)
    assert index.n==ref['volume']
    r['queries']=[]
    for rank in [index.n//2,0,index.n-1]:
        s=dict(stage='unrank')
        r['queries'].append(s)
        visible=index.walk(rank,s)
        s['stage']='inverse'
        back=s['inverse']={}
        index.walk(None,back,visible)
        assert back['rank']==rank
        s['stage']='physical'
        mid=physical_at(index,A,C,route.rows,K,s)
        s.update(stage='path',selected=sorted(i for i in mid if mid[i]))
        steps,split=route.expand(mid,w)
        s.update(stage='packing',raw=len(steps))
        steps,split,s['packing']=compact(route,mid,steps,split,w)
        assert max(map(len,steps),default=0)==route.cap
        s.update(stage='done',steps=steps,split=split)
        s.update(forecast=forecast(A,K,steps,w))
    r.update(stage='done')
try:main()
except (ValueError,OverflowError,RuntimeError) as exc:r['error']=error(exc)
print(json.dumps(r,sort_keys=True))
