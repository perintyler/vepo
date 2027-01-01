from cores290 import *
w=Work()
r=Random(290)
for _ in range(250):
    n=r.randint(1,10)
    C=[r.randrange(1,1<<n)for i in range(r.randrange(16))]
    assert hitting(C,w)==min((i for i in range(1<<n)if all(i&j for j in C)),key=lambda i:(i.bit_count(),i))
print(250,w)
assert not hitting([],w)
try:hitting([0],w);raise AssertionError
except ValueError:pass
print('pairs',hitting([3<<(2*i)for i in range(12)],w).bit_count(),w)
