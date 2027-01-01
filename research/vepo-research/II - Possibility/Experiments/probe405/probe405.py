from samples405 import *

def learn(d,c,mode,budget):
    words=tuple(s for s in sorted(c) if s not in d)
    n=len(d[0])
    assert all(len(x)==n for x in d+words)
    @cache
    def best(D,R,k):
        budget["states"]+=1
        budget["keys"]+=len(D)+len(R)
        if budget["states"]>100000 or budget["keys"]>4000000:
            raise OverflowError
        w=sum(c[t] for t in R)
        candidates=[]
        for i in range(n):
            budget["rows"]+=len(D)+len(R)
            if budget["rows"]>40000000:
                raise OverflowError
            by=defaultdict(list)
            for x in D:
                by[x[i]].append(x)
            neg=defaultdict(list)
            lower=0
            for x in R:
                if x[i] in by:
                    neg[x[i]].append(x)
                    lower+=c[x]
            children=tuple((tuple(by[a]),tuple(v)) for a,v in neg.items())
            if children!=((D,R),):
                candidates.append((lower,i,children))
        ans=(float("inf"),None)
        for lower,i,children in sorted(candidates):
            if (lower,i)>=ans:
                break
            if k==1:
                ans=(lower,i)
                break
            value=0
            for e,t in children:
                value+=best(e,t,max(0,k-1))[0]
                if value>=ans[0] and i>=ans[1]:
                    break
            ans=min(ans,(value,i))
        assert ans[1]!=None
        return (w+ans[0],ans[1])
    def build(D,R,free):
        if not free:
            assert len(D)==1 and not R
            return True
        if mode in ("front","back") or not R:
            i=free[-1] if mode=="back" else free[0]
        else:
            i=best(D,R,mode)[1]
            assert i in free
        tail=tuple(j for j in free if j!=i)
        return (i,{a:build(tuple(x for x in D if x[i]==a),tuple(x for x in R if x[i]==a),tail)
                   for a in sorted(set(x[i] for x in D))})
    tree=build(d,words,tuple(range(n)))
    if mode==0 and words:
        assert best(d,words,0)[0]==sum(c[s]*walk(tree,s)[0] for s in words)
    best.cache_clear()
    return tree
def walk(tree,s):
    v=0
    while isinstance(tree,tuple):
        i,by=tree
        v+=1
        tree=by.get(s[i],False)
    return v,tree
def cost(t,d,buckets):
    v=0
    for k,c in buckets.items():
        for s,w in c.items():
            z,hit=walk(t[k],s)
            assert hit==(s in d[k])
            v+=z*w
    return v
def train(d,buckets,mode):
    budget=Counter()
    t={k:learn(D,buckets[k],mode,budget) for k,D in d.items()}
    return t,dict(budget)
def tables(d,pairs):
    B=[]
    for label,p in pairs:
        b,stats=samples(d,p)
        B.append(b)
        print("profile",label,sum(p.values()),stats)
    result=[]
    for i in (1,3):
        for mode in ("front","back",1,2,0):
            t,budget=train(d,B[i],mode)
            print(i,mode,[cost(t,d,b) for b in B],budget)
            if mode==0:
                result.append(t)
    return result
if __name__=="__main__":
    names,pre=assemble(sys.argv[1])
    d=dictionary(names)
    print("keys",len(d),sorted((k,len(v)) for k,v in d.items()))
    tables(d,list(profiles(sys.argv[1],names)))
