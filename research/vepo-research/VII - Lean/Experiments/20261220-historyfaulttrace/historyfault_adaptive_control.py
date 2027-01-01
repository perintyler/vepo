"""An adversarial transcript follows truth until one unit of evidence remains."""
from itertools import product


def run(where,build=False):
    checked=0
    p,f,e=3,1,1
    for path in product(range(1<<p),repeat=p*(f+1)-1):
        copies=[f+1]*p
        for mask in path:
            if mask.bit_count()==1:
                i=mask.bit_length()-1
                copies[i]=max(0,copies[i]-1)
        assert sum(copies)>=1
        checked+=1
    assert 2*f+e+1==4 and len(path)+f+e+1==8
    print(checked,"truthful prefixes, at least one deletion still fits, pair cost alone too small")
