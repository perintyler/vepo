from pathlib import Path
from hashlib import sha256
import json
from itertools import product,permutations
from collections import Counter,defaultdict
from functools import cache
from order_blocks import Work
def tables():
    path=Path(__file__).parent.parent/'conditional576/joint.log'
    assert sha256(path.read_bytes()).hexdigest()=='d9c324df2a8b33b5bd8955bcb899090d4ef3f4c456cf37b37881e012baf21fb7'
    out=[]
    for table in json.loads(path.read_text().split('json ')[1]):
        H=sorted(set(j for S,d,m in table for j in S))
        tab={sum(1<<H.index(j) for j in S):(d,m) for S,d,m in table}
        assert len(tab)==len(table)==1<<len(H)
        out.append((H,tab))
    return out
def subs(m):
    i=m
    while True:
        yield i
        if not i:break
        i=(i-1)&m
def factors(tab):
    T={s:d for s,(d,m) in tab.items()}
    for i in range((len(tab)-1).bit_length()):
        for s in T:
            if s>>i&1:T[s]-=T[s^(1<<i)]
    return {s:v for s,v in T.items() if v}
def summary(H,tab):
    n=len(H)
    by=defaultdict(list)
    for s,(d,m) in tab.items():by[d].append(s)
    union=0
    stable=0
    for d,L in by.items():
        t=0
        for s in L:t|=s
        union+=tab[t][0]==d
        stable+=all(len({tab[s|1<<i][0] for s in L})==1 for i in range(n))
    index={tuple(tab[s|a][0] for a in tab) for s in tab}
    T=factors(tab)
    assert all(sum(T.get(a,0) for a in subs(s))==d for s,(d,m) in tab.items())
    print('classes',H,len(by),union,stable,len(index),'mobius',len(T),sorted(Counter(s.bit_count() for s in T).items()),sum(v<0 for v in T.values()))
    if n>1:
        print('masses',sorted(Counter(map(len,by.values())).items()))
        for i in range(n):
            print('sensitivity',H[i],sum(tab[s][0]!=tab[s|1<<i][0] for s in tab),[H[j] for j in range(n) if i!=j and any(s>>i&1 and s>>j&1 for s in T)])
def normal(tab,x,V,mode):
    d,m=tab[x]
    return tuple((tab[x|s][0]-(d if mode else 0),tab[x|s][1]^m if mode==2 else 0) for s in subs(V))
def solve(tab,mode,extra,w):
    mask=len(tab)-1
    @cache
    def level(P):
        V=mask^P
        Q={}
        w.charge('signature',len(tab))
        for x in subs(P):
            Q.setdefault(normal(tab,x,V,mode),x)
        W={}
        for j in range(mask.bit_length()):
            b=1<<j
            if b&V:
                w.charge('test',len(Q)*(1<<(V.bit_count()-1)))
                W[j]=sum(any(tab[x|s]!=tab[x|s|b] if mode==2 else tab[x|s][0]!=tab[x|s|b][0] for s in subs(V^b)) for x in Q.values())
        return W,len(Q)
    @cache
    def rec(P,k):
        w.charge('states',1,400000)
        W,l=level(P)
        L=[]
        for i in list(W)+([-1] if k<extra else []):
            d=1 if mode else l*(1<<k)
            if i!=-1:d=W[i]*(1 if mode else 1<<k)
            a,b=rec(P|1<<i,k) if i!=-1 else rec(P,k+1)
            L.append(((d+a[0],(i,)+a[1]),(d+b[0],(i,)+b[1])))
        if not L:return ((0,()),(0,()))
        return min(t[0] for t in L),max(t[1] for t in L)
    ans=rec(0,0)
    rec.cache_clear()
    level.cache_clear()
    return ans
def main():
    blocks=tables()
    w=Work()
    scores=set()
    for H,tab in blocks:summary(H,tab)
    for ds in product(*[set(d for d,m in tab.values()) for H,tab in blocks]):
        scores.add(sum(ds))
        w.charge('sums',1,400000)
    print('scores',len(scores),dict(w))
    assert len(scores)==24576
    H,tab=blocks[0]
    for mode in range(3):
        print('orders',mode,solve(tab,mode,9,w))
    print('work',dict(w))
if __name__=='__main__':main()
