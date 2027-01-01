from compile448 import *
def compile_length(t,g,active,verify=True):
    roots=[]
    for i,col in enumerate(t.columns):
        if i not in active:continue
        buckets={}
        free=((1<<t.n)-1)^(1<<i)
        expected={m:tab for m,tab in t.roots[i] if m}
        fixed=sum(tab[0] for m,tab in t.roots[i] if not m)
        for b,p in sorted(col.items()):
            o=p&t.optional
            f=p&t.fixed
            s=p&t.sample
            if not (f or o):continue
            g.L.charge("buckets",1)
            g.L.charge("entries",1<<o.bit_count(),2000000)
            row={}
            for x in subsets(o):
                d=f|x
                q=tree(t,g,d,s&~d,free)
                value=(t.n-1)*t.weight(d)+t.negative_cost(d,s&~d)
                if o:assert value==expected.get(o,{}).get(x,0)
                else:fixed-=value
                if verify:assert value==prove(t,g,q,d,s,free)
                row[x]=(value,q)
            buckets[b]=o,row
        assert fixed==0
        roots.append(buckets)
    return roots
