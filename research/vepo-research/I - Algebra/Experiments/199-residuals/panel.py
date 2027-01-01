from input import *
from residuals import search,check,advance,upsets
from cutrank import signatures
z=search(d)
print(TIP,z.peak,len(z.inside),z.discovered,z.updates,flush=True)
print(check(d,z),flush=True)
u=upsets(d)
for seq in (range(len(d)),z.order):
    a={0};sizes=[1];s=0
    for j in seq:
        a=advance(u,a,j)
        s|=1<<j
        assert len(a)==len(signatures(d,s)[0])
        sizes.append(len(a))
    print(max(sizes),sum(sizes),Counter(sizes))
print(z.order)
acc=Plan()
for i in z.order:
    acc=compose(acc,jobs[i])
    assert acc is not None
assert acc==h.base.target
print('guarded plan identical',sum(map(len,ops)))
