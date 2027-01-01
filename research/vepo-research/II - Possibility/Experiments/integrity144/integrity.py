from pathlib import Path
from collections import Counter
from source import fetch
from line_edits import compile_family
from products import bits
from itertools import accumulate
from operator import or_
from guarded_reach import Diagram,digit
from functools import cache
import sys,json
E=Path(__file__).resolve().parent
hist=json.loads((E.parent/'combined143'/'cached.json').read_bytes())
def cases143(folders):
    caches=[(json.loads((E.parent/f/'sources.json').read_bytes()),d) for f,d in zip(('obligations11','search14','history118','transfer139'),folders,strict=True)]
    def read(ref):
        for index,d in caches:
            if ref in index:return fetch(index,d,ref)
        raise KeyError(ref)
    for tag,r in hist.items():
        yield tag,r,*(read(ref) for ref in r['refs'])
def simplify(clauses):
    C=set(map(frozenset,clauses))
    result=set()
    for c in C:
        if len(c)==2:
            result.add(tuple(sorted(c)))
        else:
            assert len(c)==3
            for a in sorted(c):
                rest=c-{a}
                if rest|{-a} in C:
                    result.add(tuple(sorted(rest)))
                    break
            else:raise ValueError(c)
    return sorted(result)
def compile_dd(d,clauses):
    u=1
    for c in clauses:
        v=0
        for lit in c:
            v=d.apply(v,d.literal(lit),True)
        u=d.apply(u,v)
    return u
def count(d,u):
    @cache
    def rec(v,k):
        if v<2:return v<<(d.n-k)
        j,l,h=d.nodes[v]
        return (rec(l,j)+rec(h,j))<<(j-1-k)
    return rec(u,0)
def order(n,rules):
    pred={j:j for j in bits((1<<n)-1)}
    for a,b in rules:
        assert a<0<b
        pred[digit(-a)]|=digit(b)
    for j in pred:
        for i in pred:
            if j&pred[i]:pred[i]|=pred[j]
    grouped={}
    for j,r in pred.items():grouped[r]=grouped.get(r,0)|j
    groups=sorted(grouped.values())
    requirements={x&-x:sum((y&-y) for y in groups if y&pred[x&-x] and x!=y) for x in groups}
    return groups,requirements
def masks(locs,paths):
    index={p:1<<i for i,(p,*_) in enumerate(locs)}
    return list(accumulate((index[p] for p in paths),or_,initial=0))
def violations(rules,x):
    return sum(bool(digit(-a)&x and not digit(b)&x) for a,b in rules)
def ingest(folders):
    info={}
    for tag,r,a,b in cases143(folders):
        f=compile_family(a,b,whole_files=True)
        n=len(f.gains)
        d=Diagram(n)
        rules=simplify(f.clauses)
        u=compile_dd(d,rules)
        assert u==compile_dd(d,f.clauses)
        groups,pred=order(n,rules)
        path=masks(f.locations,r['plan']['order'])
        m=list(map(lambda x:violations(rules,x),path))
        assert not m[0] and not m[-1]
        L=max(g.bit_count() for g in groups)
        print(tag,n,len(f.clauses),len(rules),len(groups),L,sum(v>0 for v in m),max(m),count(d,u),len(d.nodes),len(d.ops),flush=True)
        info[tag]=dict(groups=groups,pred=sorted(pred.items()),rules=rules,violations=m,valid=count(d,u),n=n,paths=[row[0] for row in f.locations])
    (E/'integrity.json').write_text(json.dumps(info,sort_keys=True,indent=2))
if __name__=='__main__':ingest(sys.argv[1:] or '/var/folders/cq/441hvfwj2c54ww_jhmhysrs40000gn/T/vepo-obligations.FZXRD4lG /var/folders/cq/441hvfwj2c54ww_jhmhysrs40000gn/T/vepo-search.WpjjlwOM /var/folders/cq/441hvfwj2c54ww_jhmhysrs40000gn/T/vepo-history118.zLKNsrva /var/folders/cq/441hvfwj2c54ww_jhmhysrs40000gn/T/vepo-transfer139.giktYK2C'.split())
