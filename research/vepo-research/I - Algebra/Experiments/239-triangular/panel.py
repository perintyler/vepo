from input import *
from triangular import price
from consider import generators
from progress import _bits
from cutrank import family
from channels import Channels
from onlinevotes import compile_stream
n=len(d)
print(TIP)
hist=Counter()
states=work=measured=diff=0
for s in range(1,n):
    a=(1<<s)-1
    z=price(d,a)
    hist[z.worst]+=1
    work+=z.moves
    assert work<=1000000
    states+=z.labels
    t=[int(i>=s) for i in range(n)]
    ranks={j:i for i,j in enumerate(z.producer)}
    for j in z.producer:
        assert all(ranks[i]<=ranks[j] for i in _bits(d[j]))
    measured+=len({(x&a).bit_length() for x in d[s:] if x&a})
    seen=0
    for i,j in z.matching:
        assert not seen>>i&1 and d[j]>>i&1
        seen|=d[j]&a
    seq=z.producer+tuple(range(s,n))
    stream=compile_stream(d,Channels(d,t,seq))
    assert sum(len(stream.step(i)) for i in seq)==z.worst
    if s in (1,31,62,93,124,155,186,217,248):
        acc=Plan()
        for j in seq:
            acc=compose(acc,jobs[j])
            assert acc is not None
        assert acc==h.base.target
        print(s,z.labels,z.worst,z.moves,z.matching,flush=True)
print(hist,states,work,measured,sum(k*v for k,v in hist.items()))
