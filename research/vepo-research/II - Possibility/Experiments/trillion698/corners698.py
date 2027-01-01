from extend698 import *
args=join()
ix=Index(*args)
T=extend(*args)
rng=Random(6981)
w=Work()
for j in range(12):
    k=(ix.size-1 if j==0 else rng.randrange(ix.size))
    expected=ix.select(k,w)
    z=ix.representative(k)
    selected=set(T) if not j else {i for i in sorted(T) if rng.randrange(2)}
    actual=ImageFront(toggle(z,selected),ix.p.base,ix.p.final,ix.p.callers,ix.p.chunks)
    assert set(actual.effects())==expected
    for t,n in actual.work.items():w.charge(t,n)
    print('case',k,len(selected),len(expected))
print('work',dict(w))
