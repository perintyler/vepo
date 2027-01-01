"""Verify every joint budget against actual target and alternative graphs."""
from historybranchjoint_word_control import joint,model,probes
from historybranchrawtest_scan_control import plans


def strategies(where,nmax):
    single={(n,1<<i):w for n,i,w in probes(where,nmax)}
    for n,s,ws in plans(where,nmax):
        if (n,s) in single:
            ws=[single[n,s]]
        yield n,s,ws


def run(where,build=False):
    count=saved=0
    for n,s,ws in strategies(where,6):
        k=s.bit_count()
        assert len(ws)==(0 if n==0 else 1 if k in (0,1,n) else 2)
        saved+=k==1 and n>1
        def profile(t):
            return [joint(model(n,t),w) for w in ws]
        target=profile(s)
        for t in range(2**n):
            assert (profile(t)==target)==(t==s)
            count+=1
    print(count,"joint comparisons,",saved,"targets cheaper than raw")
