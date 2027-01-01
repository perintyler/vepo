from diagram180 import *
from math import log2
def forward(g,d,Q):
    todo=deque(bits(Q))
    reached=Counter({j:1 for j in todo})
    sent={}
    while todo:
        j=todo.popleft()
        signal=reached[j]
        if signal==sent.get(j):continue
        sent[j]=signal
        for p,opts in g.rows[j].items():
            arcs=union(z for b,z in opts)
            g.w.charge('forward',arcs.bit_count()+1)
            for b in bits(arcs):
                if reached[b]==1:continue
                guard=d.make(p,tuple(int(bool(z&b)) for _,z in opts))
                new=d.op(reached[b],d.op(signal,guard,False),True)
                if new!=reached[b]:
                    reached[b]=new
                    if new==1:todo.appendleft(b)
                    else:todo.append(b)
    return reached

def factors(g,d,reached):
    @cache
    def neg(a):
        if a<2:return 1-a
        p,ch=d.nodes[a]
        return d.make(p,tuple(map(neg,ch)))
    @cache
    def fix(a,p,i):
        q,ch=d.nodes[a]
        if q>p:return a
        if q==p:return ch[i]
        return d.make(q,tuple(fix(v,p,i) for v in ch))
    terms=[]
    for p,n in enumerate(g.dims):
        if n==1:continue
        same={}
        for i,k in combinations(range(n),2):
            v=0
            for j in bits(g.events.get((p,i,k),0)):v=d.op(v,reached[j],True)
            u=fix(v,p,i)
            assert u==fix(v,p,k)
            same[i,k]=same[k,i]=neg(u)
        if n==2:terms.append((2,same[0,1]))
        else:
            eq2=eq3=0
            for i in range(3):
                a,b=[same[i,k] for k in range(3) if k!=i]
                bit=d.make(p,tuple(int(h==i) for h in range(3)))
                both=d.op(a,b,False)
                one=d.op(d.op(a,b,True),neg(both),False)
                eq2=d.op(eq2,d.op(bit,one,False),True)
                eq3=d.op(eq3,d.op(bit,both,False),True)
            terms.extend([(2,eq2),(3,eq3)])
    return terms
def distribution(d,terms):
    w=d.w
    support=[0,0]
    for p,kids in d.nodes[2:]:support.append((1<<p)|union(support[a] for a in kids))
    def mass(m):return prod(d.dims[b.bit_length()-1] for b in bits(m))
    def visit(m,R):
        common=1
        prices={}
        for v,a in R:
            if a==1:common*=v
            if a>1:prices[a]=prices.get(a,1)*v
        used=union(support[a] for a in prices)
        assert not used&~m
        mult=mass(m^used)
        return {v*common:c*mult for v,c in rec(tuple(sorted((v,a) for a,v in prices.items()))).items()}
    @cache
    def rec(R):
        w.charge('states',1,100000)
        w.charge('terms',len(R),1000000)
        if not R:return {1:1}
        comps=[]
        for v,a in R:
            x=support[a]
            nxt=[]
            for s in comps:
                if s&x:x|=s
                else:nxt.append(s)
            comps=nxt+[x]
        w.charge('parts',len(R)**2)
        if len(comps)>1:
            H={1:1}
            for m in comps:
                J=visit(m,[(v,a) for v,a in R if m&support[a]])
                K=Counter()
                w.charge('join',len(H)*len(J))
                for u,c in H.items():
                    for v,b in J.items():K[u*v]+=b*c
                H=K
        else:
            m=comps[0]
            p=(m&-m).bit_length()-1
            H=Counter()
            for i in range(d.dims[p]):
                child=[(v,d.nodes[a][1][i] if d.nodes[a][0]==p else a) for v,a in R]
                H.update(visit(m^(1<<p),child))
        w.charge('bins',len(H),1000000)
        return H
    try:return visit((1<<len(d.dims))-1,terms)
    finally:rec.cache_clear()

def baseline(g,names):
    ans=1
    for p,n in enumerate(g.dims):
        tests=[g.rows[j][p] for j in names if p in g.rows[j]]
        ans*=len({tuple(v[i] for v in tests) for i in range(n)})
    return ans
def solve(g,Q):
    d=DD(g.dims,g.w)
    reached=forward(g,d,Q)
    terms=factors(g,d,reached)
    H=distribution(d,terms)
    total=prod(g.dims)
    assert sum(H.values())==total and all(c%v==0 for v,c in H.items())
    K={v:c//v for v,c in H.items()}
    low=baseline(g,[j for j in reached if reached[j]==1])
    high=baseline(g,[j for j in reached if reached[j]!=0])
    assert low<=sum(K.values())<=high
    return K,low,high,sum(a>1 for v,a in terms),sum(a>1 for a in reached.values())
def emit(t,g):
    K,lo,hi,F,N=solve(g,g.q)
    total=prod(g.dims)
    entropy=sum(v*c*log2(v) for v,c in K.items())/total
    print(t,total,sum(K.values()),lo,hi,len(K),F,N,round(log2(total),3),round(entropy,3),dict(g.w),flush=True)
    print('graph',t,json.dumps(sorted(K.items()),separators=(',',':')),flush=True)
if __name__=='__main__':
    for t,refs,f in chain(triples(sys.argv[1:3]),triples174(sys.argv[3:])):
        w=Work()
        try:emit(t,Graph(*model(f),w))
        except OverflowError as er:print("abstain",t,er,dict(w),flush=True)
