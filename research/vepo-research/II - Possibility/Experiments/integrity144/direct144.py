from extensions import *
from source import index_file
from itertools import permutations
from random import Random
def direct(a,b,index,rule,X):
    sites={p:[index_file({p:s.get(p,b'')}) for s in (a,b)] for p in a.keys()|b.keys()}
    def endpoint(side):
        P={}
        D=set()
        for r in sites.values():
            ps,ds=r[side]
            D.update(ds)
            for n,row in ps.items():P.setdefault(n,[]).extend(row)
        return P,D
    rows=[endpoint(i) for i in [0,1]]
    names={n for r in rows for n in r[0] if max(len(v[0].get(n,())) for v in rows)==1}
    keep={}
    for d in rows[0][1]|rows[1][1]:
        if d[0] not in names:continue
        seq=[v[0].get(d[0]) for v in rows if d in v[1]]
        if all(seq):keep[d]=set(row[0] for row in seq)
    probes=0
    for x in X:
        P={}
        D=set()
        for p,t in sites.items():
            ps,ds=t[int(bool(index.get(p,0)&x))]
            for n,row in ps.items():
                if n in names:P.setdefault(n,[]).extend(row)
            D.update(ds)
        probes+=len(P)+len(D)
        assert probes<=40000000
        ok=all(len(v)<=1 for v in P.values()) and all(d[0] in P and P[d[0]][0] in keep[d] for d in D if d in keep)
        assert ok==(violations(rule,x)==0)
    return len(keep),probes
def oracle():
    rng=Random(14401)
    for n in range(2,9):
        for _ in range(8):
            clauses={(-i,j) for i in range(1,n+1) for j in range(1,n+1) if i!=j and rng.random()<.14}
            groups,pred=order(n,clauses)
            N,w=extensions(pred)
            assert N==sum(all(not violations(clauses,x) for x in accumulate(perm,or_)) for perm in permutations(groups))
    a={'A':b'fn foo() {}\n','C':b'foo();\n1\n2\n3\n'}
    b={'B':a['A'],'C':b'1\n2\n3\nfoo();\n'}
    h=compile_family(a,b)
    print('hunk',h.locations,h.clauses)
    assert len(h.gains)==4
    allowed=lambda x:all(any(bool(x&digit(abs(i)))==(i>0) for i in c) for c in h.clauses)
    assert allowed(3) and allowed(5) and not allowed(3&5)
    u=compile_family(a,b,whole_files=True)
    assert len(order(3,simplify(u.clauses))[0])==2
if __name__=='__main__':
    oracle()
    for tag,r,a,b in cases143(sys.argv[1:] or '/var/folders/cq/441hvfwj2c54ww_jhmhysrs40000gn/T/vepo-obligations.FZXRD4lG /var/folders/cq/441hvfwj2c54ww_jhmhysrs40000gn/T/vepo-search.WpjjlwOM /var/folders/cq/441hvfwj2c54ww_jhmhysrs40000gn/T/vepo-history118.zLKNsrva /var/folders/cq/441hvfwj2c54ww_jhmhysrs40000gn/T/vepo-transfer139.giktYK2C'.split()):
        fact=read()[tag]
        index={p:1<<i for i,p in enumerate(fact['paths'])}
        path=list(accumulate((index[p] for p in r['plan']['order']),or_,initial=0))
        pred=dict(fact['pred'])
        groups=sorted(fact['groups'],key=lambda g:pred[g&-g].bit_count())
        Y=list(accumulate(groups,or_,initial=0))
        assert all(not violations(fact['rules'],x) for x in Y)
        print(tag,len(path),len(Y),direct(a,b,index,fact['rules'],path+Y),flush=True)
