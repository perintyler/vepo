from view import *
def unpack(plan):
    keys=set()
    for i,(k,h) in enumerate(plan):
        p=next((n for c,f,n in rows[i] if n),0)
        keys.update((i,j) for j in list(range(h))+list(range(p,p+k-h)))
    return keys
def tier(k):return k[0],next(c for c,f,n in rows[k[0]] if k[1]<n)
def test(plans):
    a,b=map(unpack,plans)
    common=a&b
    print(len(common),len(a),len(b))
    fails=[]
    for t in [a,b]:
        reject=set()
        vals={}
        prices=[sorted([tier(key)[1] for key in t if key[0]==i]) for i in range(len(rows))]
        for pair in combinations(sorted(t),2):
            sig=tuple(map(tier,pair))
            if sig not in vals:
                dp=[1]*21
                for i,r in enumerate(rows):
                    last=0
                    z=[0]*21
                    for c,f,n in r:
                        v=f+sum(d<=c for d in prices[i])-sum(i==p and d<=c for p,d in sig)
                        if v<=last: continue
                        last=v
                        limit(w,'actual',21-c,8000000)
                        for e in range(c,21):z[e]=max(z[e],v*dp[e-c])
                    dp=z
                vals[sig]=dp[-1]
            if vals[sig]<V:reject.add(tuple(tier(k) for k in pair if k in common))
        fails.append(reject)
        print('fails',len(reject),sorted(reject)[:5])
    print('both',fails[0]&fails[1],w)
if __name__=='__main__':test(json.loads(Path('cover.json').read_text()))
