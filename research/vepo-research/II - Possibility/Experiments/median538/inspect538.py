from outside537 import *
from ordinal_diagram import min_fill,address
from ordinal_rules import simplify
from fractions import Fraction
from collections import Counter
from math import log2

def load():
    import outside537
    p=Path(outside537.__file__).with_name('total.log')
    assert sha256(p.read_bytes()).hexdigest()=='d2fb768547662eff91cdc05bffc6f4a2b950ab1280ce64e21f4afd5b5e9f93a2'
    z=json.loads(p.read_text().splitlines()[-1][7:])
    mapping,sizes,leaves=data()
    N=sum(sizes)
    return N,{int(i):v for i,v in z.items()},leaves

def constraints(leaf):
    _,fixed,C,order=leaf
    return [(i,) for i in fixed]+list(map(tuple,C))
def inspect():
    N,M,L=load()
    print(len(M),len([i for i in M if i>2182]))
    for include in [True,False]:
        P={i if x*2>N else -i for i,x in M.items() if x*2!=N and (include or i<=2182)}
        for i,leaf in enumerate(L):
            C=constraints(leaf)
            false=[r for r in C if all(-j in P for j in r)]
            costs=[min(abs(2*M[abs(j)]-N) for j in r) for r in false]
            print(i,len(false),max(costs,default=0)/N,false[:3])
if __name__=='__main__':inspect()
