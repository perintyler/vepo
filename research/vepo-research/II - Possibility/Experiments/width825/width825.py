from panel824 import read,cases,FactoredSpectrum,Slice,Budget,witness,gc,json

def extrema(q,b):
    result=[]
    for sign in [0,1,-1]:
        w=Budget()
        scale=len(b)+1
        a=q.minimize([scale*v+sign for v in b],w)
        n=len(a.changes)
        value=sum(b[j] for j in a.changes)
        assert a.cost==scale*value+sign*n
        result.append(dict(k=n,value=value,ties=a.count,work=w,ids=sorted(a.changes)))
    mid,l,h=result
    assert l['k']<=mid['k']<=h['k'] and l['value']==mid['value']==h['value']
    if l['k']==h['k']:assert mid['ties']==l['ties']==h['ties']
    else:assert mid['ties']>=l['ties']+h['ties']
    return result

if __name__=='__main__':
    for (key,args),r in zip(cases(),read('bytes824'),strict=True):
        gc.collect()
        assert json.loads(json.dumps(key))==r['key']
        z=FactoredSpectrum(*args,delay=8 if key in ['double','greedy',((16,0),5)] else 2)
        query=Slice(z,r['d'])
        del z
        out=dict(key=key,d=r['d'],k0=r['k'],b0=r['minimum']['bill'])
        try:
            mid,l,h=extrema(query,[v for p,t,v in args[-1]])
            out.update(all=mid,small=l,large=h,W=l['k']-r['k'],saved=out['b0']-l['value'])
            assert out['W']>=0 and out['saved']>=0 and bool(out['W'])==bool(out['saved'])
            if key in ['double','greedy']:
                assert (mid['value'],mid['ties'])==((32797,12) if key=='double' else (32229,18))
                bill,a,b,w=witness(*args,frozenset(l['ids']),r['d'])
                assert sum(a[i]!=b[i] for i in a)==r['d'] and bill[1]==l['value']
                out.update(bill=bill,check=w)
        except OverflowError as err:out['unknown']=str(err)
        print(json.dumps(out,sort_keys=True))
        del query
