from trace_verify import index_paths
from collections import Counter
from itertools import product
from trace_product import factor_counts,histogram

def expected(S,r):
    roots={}
    for w,v in S.items():
        k=0
        while w[-len(r):]==r:
            w=w[:-len(r)]
            k+=1
        roots.setdefault(w,{})[k]=v
    if any(sum((-1)**i*x for i,x in f.items()) for f in roots.values()):
        return 'no'
    if any(max(f)-min(f)>2 for f in roots.values()):
        return 'unknown'
    return 'yes'

def main(n,limit,blocks):
    c=Counter()
    words=[w for i in range(n+1) for w in product((0,1),repeat=i)]
    rows=[[(0,2*i+1,1),(1,2*i+2,1)] if i<2**n-1 else [] for i in range(len(words))]
    for values in product(range(limit+1),repeat=len(words)):
        if not any(values):
            continue
        S={w:v for w,v in zip(words,values) if v}
        final={i:v for i,v in enumerate(values) if v}
        chk=index_paths(rows,{0:1},final,work=c)
        for r in blocks:
            tag,left=chk.divide([(),r])
            assert tag==expected(S,r),(S,r,tag)
            c[tag]+=1
            if tag!='no':
                pair=factor_counts(S,{0:1,len(r):1})
                if tag=='yes':
                    assert pair and pair[1]=={():1,r:1}
                    assert all(left.count(w)==k for w,k in pair[0].items())
                    assert left.mass==sum(pair[0].values())
                else:
                    c['unknown_yes' if pair and pair[1]=={():1,r:1} else 'unknown_no']+=1
    print(c,flush=True)
main(3,1,[(0,)])
main(2,2,[(0,),(1,),(0,1),(1,1)])
