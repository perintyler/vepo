from input import *
from clauses import factors
from separators import components
from broadcast import _window,_count
from progress import _bits
a=(15,23,35,49,59,76,80,86,93,100,104,108,115,122,138,144,166,174,178,181,185,186,194,197,199,201,202,204,210,215,226,233,235)
n=len(d)
c=_count(d)
def show(name,chain):
    assert len(chain)<=256
    y=factors(d,chain)
    assert not any(i&j for i in y for j in y if i!=j)
    print(name,len(chain),len(y),sum(s.bit_count() for s in y),max(map(int.bit_count,y)),max(c(x)-(c(chain[j-1]) if j else 0) for j,x in enumerate(chain)))
    return y
print(TIP)
p=[sum(_window(d,a,i,i+1)) for i in range(len(a)+1)]
assert show('projection',p)==tuple(sorted(components(d,sum(1<<i for i in a))))
show('chronological',[(1<<(i*n//len(a)))-1 for i in range(len(a)+1)])
show('fine',[(1<<i)-1 for i in range(n+1)])
show('downsets',[d[i] for i in a]+[(1<<n)-1])
