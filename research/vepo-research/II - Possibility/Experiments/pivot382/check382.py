from pivot382 import *
from pathlib import Path
V,C,rep,R,L=data()
seen=set();n=0
for row in (Path(__file__).parent/'lower.log').read_text().splitlines():
    if not row.startswith('lock '):continue
    _,v,k,a,b=row.split()
    A,B=[{j for j in rep if int(m,16)>>j&1}for m in (a,b)]
    assert valid(A,C)and valid(B,C)and int(v)in A^B
    Z=sorted(A^B)
    assert not seen.intersection(Z) and 2<len({V[i-1]for i in Z})==int(k)
    seen.update(Z);n+=1
    assert len(Z)<=16
    relevant=[c for c in C if set(Z)&set(map(abs,c))]
    count=0
    for bits in product([0,1],repeat=len(Z)):
        X=A^{i for i,q in zip(Z,bits)if q}
        count+=valid(X,relevant)
    assert count==2
    print(v,k,len(Z),2**len(Z),count)
assert n==4
F=[set(),{1,2,3},{1,4,5}]
supports=[a^b for i,a in enumerate(F)for b in F[:i]]
assert min(map(len,supports))>2 and all(a&b for a in supports for b in supports)
assert not set.intersection(*supports)and all({1,2}&a for a in supports)
print("Sol",1,2)
