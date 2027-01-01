"""Uniform positive weights may let extra keys compensate for missing ones."""
from historycapacityinterval_range_control import pays,product,criterion


def run(where,build=False):
    w={0,1}
    v={0,2,3}
    assert not w<=v
    for a in range(4):
        for b in range(a,7):
            assert pays(w,v,(a,)*4,(b,)*4)==(b<=2*a)
    source=[v,{1}]
    target=[w,{2,3}]
    assert set.union(*source)==set.union(*target)
    assert criterion(source,target,0,(1,)*4,(2,)*4)
    assert not criterion(source,target,0,(1,)*4,(3,)*4)
    print("same alphabet, positive weights change transfer at maximum three")
