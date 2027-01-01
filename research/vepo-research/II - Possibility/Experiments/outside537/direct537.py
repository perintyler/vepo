from outside537 import *
from collections import Counter
from random import Random
from ordinal_rules import simplify

def main():
    _,sizes,L=data()
    j=16
    _,fixed,C,order=L[j]
    w,u=Work(),Work()
    I=compile_index(set(order),C,order,w)
    z=outside(C,order,I,u)
    rng=Random(537)
    freq=Counter(abs(i) for c in C for i in c)
    for name,group in [('uniform',rng.sample(order,12)),('high',[i for i,k in freq.most_common(12)])]:
        a=Work()
        for i in group:
            try:
                forced,R=simplify(C,(i,),a)
            except ValueError:raise
            V=set(order)-set(map(abs,forced))
            Z=compile_index(V,R,[v for v in order if v in V],a)
            assert Z[0]==z[i]
        print(name,group,dict(a))
    print('forward',dict(w),'outside',dict(u))
if __name__=='__main__':main()
