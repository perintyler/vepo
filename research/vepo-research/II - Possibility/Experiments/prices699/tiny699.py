from prices699 import *
ix=Index(*join())
p=Prices(ix)
w=Work()
for j in (0,5,10,12):
    ids=[t for g in collect(ix)[:j] for t,n in g]
    assert len(ids)<=13
    points=set()
    for subset in subsets(ids):
        key=71*sum(1<<i for i in subset)
        delta=minus(min(c for c,d in ix.select(key,w)),(10,2195,14))
        assert read(p.tables[j],delta)
        points.add(delta)
    assert len(points)==sum(t.bit_count() for t in p.tables[j].values())
    print('partial',j,len(ids),len(points))
print('work',dict(w))
