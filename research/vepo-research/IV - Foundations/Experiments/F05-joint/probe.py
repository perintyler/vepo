"""Probe the literal directly via its independent boundary inequalities."""
from itertools import product

for m,k in product([2,4],[1,2]):
    b = m.bit_length()-1
    domain = list(product(range(m),repeat=2*k))
    def ask(x,y):
        return all(a+t<m for a,t in zip(x,y))
    mandatory = set()
    calls = 0
    for i in range(2*k):
        for t in range(1,m):
            x = [m-1]*(2*k)
            x[i] = t-1
            z = x.copy()
            z[i] += 1
            options = [y for y in domain if ask(x,y)!=ask(z,y)]
            calls += 2*len(domain)
            assert len(options)==1 and options[0][i]==m-t
            mandatory.update(options)
    assert len(mandatory)==2*k*(m-1)
    assert max(sum(a.bit_count() for a in row) for row in mandatory)==b
    for x in domain:
        for i in range(2*k):
            lo,hi = 0,m
            for _ in range(b):
                threshold = (lo+hi)//2
                query = [0]*(2*k)
                query[i] = m-threshold
                calls += 1
                if ask(x,query):
                    hi = threshold
                else:
                    lo = threshold
            assert hi==lo+1 and x[i]==lo
    print("m k fixed adaptive min-radius calls",m,k,len(mandatory),2*k*b,b,calls)
