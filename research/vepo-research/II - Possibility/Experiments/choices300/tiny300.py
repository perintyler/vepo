from choices300 import *
w=Work();rng=Random(300)
for i in range(250):
    n=1+i%10
    C=[rng.randrange(1,1<<n)for _ in range(i%17)]
    H=[m for m in range(1<<n)if all(m&c for c in C)]
    size=min(m.bit_count()for m in H)
    assert minimum(C,w)==[m for m in H if m.bit_count()==size]
print('cases',250,w)
