from totalgate import Selector
from itertools import product,combinations
total=counts=degrees=certs=0
for k,s,b,shares in ((3,1,1,1),(4,1,1,2),(3,2,1,2),(3,3,1,1),(4,3,1,1),(3,2,2,1)):
    g=Selector(1,s,b,shares,k)
    cols=[('pad',i) for i in range(g.pads)]
    for t in range(s):
        cols += [('table',t,p,j,i) for p in range(1 if t==0 else 2**b)
                 for j in range(1 if t==s-1 else b) for i in range(shares)]
    assert g.bits==len(cols)+k
    labels=[]
    for bits in product(range(2),repeat=len(cols)):
        x=dict(zip(cols,bits))
        label=g.label(sum(bits[:g.pads])+g.pointer(x.__getitem__))
        labels.append(label)
        for key in range(k):
            assert g.accepts(lambda p:x[p] if p[0]!='key' else p[1]==key)==(label==key)
            counts+=1
    for q in range(shares):
        for mask in combinations(range(len(cols)),q):
            for vals in product(range(2),repeat=q):
                fixed=dict(zip(mask,vals))
                rows=[h for codes,h in zip(product(range(2),repeat=len(cols)),labels)
                      if all(codes[i]==v for i,v in fixed.items())]
                for key in range(k):
                    coeff=[int(h==key) for h in rows]
                    for j in range(len(cols)-q):
                        for m in range(len(coeff)):
                            if m>>j&1:coeff[m]-=coeff[m^(1<<j)]
                    assert max(m.bit_count() for m,x in enumerate(coeff) if x)>=g.work-q
                    degrees+=1
                total+=len(rows)
                assert total<1000000
    # Designated all-zero selector answers, reachable output keys per fixed subset.
    for q in range(k+shares):
        for cols0 in combinations(range(len(cols)),q):
            blocked=sum(1<<(len(cols)-i-1) for i in cols0)
            avail={key for row,key in enumerate(labels) if not row&blocked}
            assert len(avail)==k or q+len(avail)>k+shares-1
            certs+=1
    print(k,s,b,shares,counts,degrees,certs,total,flush=True)
