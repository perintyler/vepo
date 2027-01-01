"""Exhaust every three-label alternative for three acquired entries."""
from historycorpusnumber_first_control import number,faithful,product


def run(where,build=False):
    maps=list(product(range(3),repeat=3))
    count=0
    for flags,f in product(product(range(2),repeat=3),maps):
        ts=list(enumerate(flags))
        r=number(ts,f)
        assert faithful(ts,f,r)
        for alt in maps:
            if faithful(ts,f,alt):
                assert len(set(alt))>=len(set(r))
                assert all(alt[i]!=alt[j] or r[i]==r[j] for i,j in product(range(3),repeat=2))
                count+=1
    print(count,"faithful alternatives refine the returned numbering")
