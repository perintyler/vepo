from itertools import combinations
from bulk import Bulk
from git_replay import Index
from guards import Leaf, prefixes

def subsets(xs):
    for k in range(len(xs)+1):
        yield from map(set,combinations(xs,k))
def comparable(p,q):
    return p==q or p.startswith(q+b'/') or q.startswith(p+b'/')
def trees(xs):
    return [s for s in subsets(xs) if all(not comparable(p,q) for p,q in combinations(s,2))]
def load(tree):
    i=Index()
    for k,v in tree.items():
        i.change(k,v)
    i.work.clear()
    return i

if __name__=='__main__':
    hosts=trees(b'a a/b a/b/c a/b/y a/b/c/d a/z a/x a/x/y d d/e q'.split())
    supports=trees(b'a a/b a/b/c a/x d d/e'.split())
    total=success=0
    for names in supports:
        for kept in subsets(names):
            out=dict.fromkeys(kept,Leaf(0o120000,b'link'))
            plan=Bulk(names,out)
            for host in hosts:
                data=dict.fromkeys(host,Leaf(0o100755,b'old'))
                good=not any(comparable(p,q) for p in host for q in names)
                result=load(data|out if good else data)
                for mode in [False,True]:
                    total+=1
                    assert total<=2000000
                    i=load(data)
                    assert plan.execute(i,adaptive=mode)==good
                    assert result.files==i.files and result.counts==i.counts
                    assert i.work['write']==(len(kept) if good else 0)
                    assert i.work['count_update']==(len(kept|{a for k in kept for a in prefixes(k)}) if good else 0)
                    probes=i.work['value']+i.work['shape']
                    if good:
                        success+=1
                        if not mode:
                            assert probes==len(names|{a for k in names for a in prefixes(k)})
                        elif not host:
                            assert probes==len({k.split(b'/')[0] for k in names})
    print('supports hosts attempts accepted',len(supports),len(hosts),total,success)
