"""Check the obstruction at width three and all padded scan lengths."""
from historyviewjointbasis_support_control import read,words,covers


def run(where,build=False):
    for n in range(4):
        pool=read(where,"rawPool",n)
        keys=read(where,"poolFor",n)
        for z,w in enumerate(words(where,"poolFor",n)[2**n:]):
            assert len(w)==n+2*(n+1)*z.bit_count()
        if n<=2:
            assert all(covers(pool,k) for k in keys)
        else:
            k=keys[8+3]
            assert k[1]==k[2]==k[4]!=k[3]
            assert not any(p[1]==p[2]==p[4]!=p[3] for p in pool)
            assert not covers(pool,k)
    print("Raw pool sufficient through width two, fails at three on the first two bits")
