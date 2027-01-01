from map602 import *
def frontier(dag,Q,w):
    at=defaultdict(int)
    nxt=[]
    start=0
    rnd=Random(602)
    k=[rnd.randrange(2,10000) for i in range(dag.n+1)]
    low=[0,1]
    score=[0,1]
    for i,l,h in dag.nodes[2:]:
        low.append(low[l]);score.append(score[l]+k[i]*(score[h]-score[l]))
    value=[]
    for u in Q:
        codes={}
        def rec(v):
            if v<2:return 0
            if v not in codes:
                i,l,h=dag.nodes[v]
                edges=rec(l),rec(h)
                w.charge('labels',1,12000)
                bit=1<<len(nxt)
                at[i]|=bit
                nxt.append(edges)
                value.append((score[v]-low[v])*Q[u])
                codes[v]=bit
            return codes[v]
        start|=rec(u)
    active={start}
    counts=[]
    for i in sorted(at):
        A=at[i]
        out=set()
        for q in active:
            w.charge('keys',1)
            m=n=q&~A
            w.charge('advance',(q&A).bit_count())
            for j in bits(q&A):
                l,h=nxt[j]
                m|=l
                n|=h
            out.add(m)
            out.add(n)
            if len(out)>=120000:
                sig=set()
                for x in out:
                    w.charge('eval',x.bit_count())
                    sig.add(sum(value[j] for j in bits(x)))
                return i,len(out),len(sig)
        counts.append((len(out),i))
        active=out
    return sorted(counts,reverse=True)
def main():
    p,D,dag,b,Q,ix=read()
    w=Work()
    i,a,z=frontier(dag,Q,w)
    print('source',i,D[i-1],a,z,dict(w))
if __name__=='__main__':main()
