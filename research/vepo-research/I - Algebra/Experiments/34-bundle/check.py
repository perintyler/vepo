from collections import OrderedDict,Counter
from start import load
from row_hint import certify
from solve import visible


def lru(plans,capacity):
    cache=OrderedDict()
    misses=0
    for plan in plans:
        for x in plan:
            if x not in cache:
                misses+=1
                cache[x]=None
                if len(cache)>capacity:
                    cache.popitem(last=False)
            else:
                cache.move_to_end(x)
    return misses


def test():
    g,plans,obs=load()
    used=set().union(*(p for p,_ in plans.values()))
    single={next(iter(c)):t for t,c in obs if len(c)==1}
    assert set(single)==used
    # Each single omission permits some wrong answer even revealing all other rows.
    for v,t in single.items():
        assert certify({x:ps for x,ps in g.items() if x!=v},t,(1,1)) is None
    print('global singleton tests',len(single))
    for kind in ('individual','pooled','full'):
        schedule=[]
        count=Counter()
        for t,(p,expected) in plans.items():
            rows,pending=visible(g,t,{'individual':p,'pooled':used,'full':g}[kind])
            assert certify(rows,t,(1,1))==expected
            if kind=='individual':
                assert rows.keys()==p
            schedule.append(tuple(rows))
            count.update(dict(rows=len(rows),vertices=len(rows)+len(pending),
                              arcs=sum(map(len,rows.values()))))
        print(kind,dict(count))
        for capacity in (0,8,32,128,256,308,468):
            print(capacity,lru(schedule,capacity),lru(schedule[::-1],capacity))


if __name__=='__main__':
    test()
