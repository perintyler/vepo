from signal657 import *
def anchored(V,B,T,w,x):
    F=sorted(B|T)
    assert valid(x,F)
    by=defaultdict(set)
    for r in F:
        for t in r:by[abs(t)].add(r)
    lose={}
    def damaged(M):
        for r in set().union(*(by[i] for i in M)):
            w.charge('cofactors',len(r))
            if not any((x[abs(t)]^(abs(t) in M))==(t>0) for t in r):yield r
    for r in sorted(T):
        S=frozenset(abs(t) for t in r if x[abs(t)]==(t>0))
        if not S:continue
        fail=set(damaged(S))
        if r not in fail or not fail.isdisjoint(B):continue
        lose[r]=S,fail-{r}
    return x,lose


def probe(p,V,B,T,G,D,K,plan):
    examples=next(ex for pair,v,c,e,d,ex in formulas() if pair==p[:2])
    base=B|set(G)
    pools=defaultdict(dict)
    for a,example in enumerate(examples):
        x={i:i in example and i not in (1,2) for i in V}
        w=Work()
        x,lose=anchored(V,base,T,w,x)
        summary=[]
        for kind,rows,pos in [('positive',D.values(),True),('caller',D.values(),False),('chunks',[r for p,r,n in K],False)]:
            h=Work()
            good=visible(base,rows,lose,x,lose,h,pos)
            trial=greedy({r:lose[r] for r in good},h)
            summary.append((kind,len(good),len(trial),h['cells'],h['lanes']))
            pool=pools[kind]
            for r in sorted(good):
                if r not in pool or len(pool[r][1])>len(lose[r][1]):pool[r]=((a,lose[r][0]),lose[r][1])
        print('donor',p,a,len(lose),summary)
    for kind,pool in pools.items():
        trial=greedy(pool,Work())
        excluded=set().union(*(pool[r][1] for r in trial))
        allowed=T-excluded
        assert trial<=allowed
        for r in trial:
            a,S=pool[r][0]
            z=toggle({i:i in examples[a] and i not in (1,2) for i in V},S)
            assert valid(z,base|allowed-{r}) and not valid(z,[r])
            assert not z[1] and not z[2]
        print('mixed',p,kind,len(pool),len(trial),len(excluded))
        print('proof',json.dumps([p,kind,sorted(excluded),[[r,pool[r][0][0],sorted(pool[r][0][1])] for r in sorted(trial)]]))
if __name__=='__main__':
    for args in problems():probe(*args)
