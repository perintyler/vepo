from map602 import *
def frontier(dag,Q,w):
    at=defaultdict(int)
    nxt=[]
    start=0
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
            if len(out)>130000:raise OverflowError(i)
        counts.append((len(out),i))
        active=out
    return sorted(counts,reverse=True)
def main():
    p,D,dag,b,Q,ix=read()
    w=Work()
    counts=frontier(dag,Q,w)
    print('peak',[(z,D[i-1]) for z,i in counts[:10]],dict(w))
    print('fixed',projected(dag,Q,counts[0][1],w),dict(w))
if __name__=='__main__':main()
