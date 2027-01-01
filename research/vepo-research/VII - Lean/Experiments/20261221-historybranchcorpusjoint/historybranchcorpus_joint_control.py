"""Verify the weaker joint support and the explicit two-bit example."""
from historybranchcorpus_raw_control import check,support,model


def run(where,build=False):
    d={1,3}
    a={1,2,3}
    assert support(2,d,a,False) and not support(2,d,a,True)
    assert not support(2,{1},a,False)
    for n in [1,2,3]:
        count,r=check(n,list(range(n+4)),[model(n,s) for s in range(2**n)],False)
        assert (r>0)==(n>=2)
        print(count,"joint corpora at width",n,"strict",r)
