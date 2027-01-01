from fractions import Fraction as F
from itertools import product
from collections import defaultdict
def options(n):
    choices=[(a,b) for a,b in product(range(-n,n+1),repeat=2) if a*b and a!=b]
    vals={}
    for a,b in choices:
        vals[a,b]=tuple((F(t)**b-F(t)**a)/(F(t)**b-1) for t in (2,3,5,7))
    table=defaultdict(list)
    for x,y in product(choices,repeat=2):
        table[tuple(a*b for a,b in zip(vals[x],vals[y]))].append((x,y))
    for x,y in product(choices,repeat=2):
        if any(a+b==1 for a,b in zip(vals[x],vals[y])):continue
        search=tuple(a*b/(a+b-1) for a,b in zip(vals[x],vals[y]))
        for u,v in table.get(search,[]):
            yield (u,x,y,v)
if __name__=='__main__':
    w=list(options(4))
    print(len(w))
    print(*w[:10],sep='\n')
