from overlap import *
def order(U,items,how,priority):
    adj={b:0 for b in bits(U)}
    for m,i,v in items:
        for b in bits(m):adj[b]|=m^b
    tables=[]
    receipts=[]
    w=Counter()
    while adj:
        def score(b):
            m=adj[b]
            degree=m.bit_count()
            fill=0
            if how=='fill':
                w['ops']+=degree
                assert w['ops']<=40000000
                fill=sum((m&~adj[a]).bit_count()-1 for a in bits(m))//2
            return fill,degree,priority[b]
        b=min(adj,key=score)
        m=adj.pop(b)
        parts=[size for s,size in tables if s&b]
        tables=[t for t in tables if not t[0]&b]
        size=sum(parts)+1
        rows=1<<m.bit_count()
        w['width']=max(w['width'],m.bit_count())
        w['cells']+=rows*(size+1)
        w['entries']+=2*rows
        for a in bits(m):
            adj[a]=(adj[a]|m)&~(a|b)
        tables.append((m,size))
        receipts.append((b,m,size))
    return receipts,w
def plan(seq):
    used=[]
    peak=ops=0
    for b,m,size in seq:
        parts=sorted(s for k,s,c in used if k&b)
        width=1<<m.bit_count()
        w=1
        for h in parts:
            ops+=2*width*w*(h+1)
            w+=h
        assert w==size
        ops+=width*size*2
        cells=width*(size+1)
        peak=max(peak,sum(c for k,s,c in used)+cells)
        used=[entry for entry in used if not entry[0]&b]+[(m,size,cells)]
    w=1
    for s in sorted(s for k,s,c in used):
        ops+=w*(s+1)
        w+=s
    return ops,peak
def choose(U,terms):
    rng=Random(11401)
    best=None
    idx=list(bits(U))
    touches=0
    for j in range(64):
        if j and j%2==0:rng.shuffle(idx)
        seq,w=order(U,terms,['degree','fill'][j%2],{b:i for i,b in enumerate(idx)})
        touches+=w['ops']+len(idx)**2
        assert touches<40000000
        ops,peak=plan(seq)
        score=(w['cells'],ops,peak,w['entries'],w['width'],j)
        if best is None or score<best:best,answer=score,seq
    return best,answer,touches
if __name__=='__main__':
    for tag in tags:
        f=Family(tag)
        goal,seq,k=choose(f.U,[q for q in terms(f) if q[0].bit_count()<10])
        print(tag,goal,k)
