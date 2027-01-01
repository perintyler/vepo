from overlap import *
def order(U,items,how):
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
            return fill,degree,b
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
if __name__=='__main__':
    for tag in tags:
        f=Family(tag)
        data=terms(f)
        base=tuple(r for r in data if r[0].bit_count()<10)
        print(tag,'raw degree',order(f.U,data,'degree')[1])
        for how in ['fill','degree']:
            rows,w=order(f.U,base,how)
            print(how,w)
            if tag=='021':print([(b.bit_length(),m.bit_count(),size) for b,m,size in rows if m.bit_count()>=8])
