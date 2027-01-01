from collections import Counter
import ast
from fractions import Fraction
from pathlib import Path
E=Path(__file__).resolve().parent
data={}
for d in ["measure458","pack459","planes462"]:
    for line in (E.parent/d/"main.log").read_text().splitlines():
        if not line.startswith("result "):continue
        n=int(line.split()[1])
        h=Counter(dict(ast.literal_eval(line[line.index("["):line.index("]")+1])))
        assert sum(h.values()).bit_count()==1 and n not in data and h[0]>=0
        data[n]=h
assert sorted(data)==[4,5,6,7,9,10,11,12,14,18]
H=Counter({0:1})
for n,h in sorted(data.items()):
    K=Counter()
    for a,x in H.items():
        for b,y in h.items():K[a+b]+=x*y
    H=K
    print(n,"nonzero",sum(h.values())-h[0],"of",sum(h.values()),"mean",float(Fraction(sum(a*x for a,x in h.items()),sum(h.values()))))
N=sum(H.values())
assert N.bit_count()==1 and max(H)==99
extra=642-(N.bit_length()-1)
assert extra>=0
for k in [1,10,25,50,75,99]:
    p=Fraction(sum(x for a,x in H.items() if a>=k),N)
    print("at least",k,p,float(p))
mu=Fraction(sum(a*x for a,x in H.items()),N)
print("mean",mu,float(mu),"free",extra)
print("multiplicities before free",sorted(H.items()))
