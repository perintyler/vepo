from attack import *
data=load()
rows=[data[p] for p in roster(data)]
w=Counter()
search=setup(rows,20,81,V,w)
tests=list(combinations_with_replacement(range(9),2))
@lru_cache(None)
def score(plan,attack):
    dp=[1]*21
    for i,(k,h) in enumerate(plan):
        t=next((n for c,f,n in rows[i] if n),0)
        last=0
        z=[0]*21
        for c,f,n in rows[i]:
            v=f+(max(0,h-attack.count(i))+min(k-h,n-t) if n else 0)
            if v<=last: continue
            last=v
            limit(w,'price',21-c,18000000)
            for e in range(c,21):z[e]=max(z[e],v*dp[e-c])
        dp=z
    return dp[-1]
@lru_cache(None)
def get(group):return search(group)
def go(A,B):
    a=get(A)
    if not a:return None
    b=get(B)
    if not b:return None
    for s in tests:
        if score(a,s)<V and score(b,s)<V:
            assert s not in A+B
            return go(A+(s,),B) or go(A,B+(s,))
    return a,b
try:
    result=go(((0,1),),((),))
    print(result)
    if result: Path('cover.json').write_text(json.dumps(result))
finally:print(w)
