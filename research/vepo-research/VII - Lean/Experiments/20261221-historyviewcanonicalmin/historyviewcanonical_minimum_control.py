"""Check all small lengths and irredundancy."""
from historyviewcanonical_force_control import minimal,covers


def run(where,build=False):
    for n in range(4):
        raw= minimal(where,n,1)
        red= minimal(where,n,2)
        assert len(raw)==2*(2**n-1)-n and len(red)==2**n-1
        for pool in [raw,red]:
            assert len(set(pool))==len(pool)
            assert all(not covers(set(pool)-{p},p) for p in pool)
        print(n,len(raw),len(red))
