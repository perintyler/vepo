from proof384 import *
from random import Random
def dual(B,w):
    A=[frozenset()]
    for b in B:
        w.charge("terms",len(b)*len(A),100000)
        T={a|{i}for a in A for i in b}
        w.charge("subset",len(T)**2)
        A=minimal(T)
    return A
def small(n,F):
    bad=set();faces=set()
    for i in F:
        done={i}
        for j in sorted(F,key=lambda j:(i^j).bit_count()):
            if i==j:continue
            sub=[k for k in F if k not in (i,j)and not (i^k)&(j^k)]
            if (i^j).bit_count()<=2 or any(k in done and (k^j).bit_count()<=2 for k in sub):done.add(j)
            else:
                bad.add(i^j)
                if not sub:faces.add(i^j)
    bits=lambda t:frozenset(i for i in range(n)if t>>i&1)
    B=minimal(map(bits,faces))
    assert B==minimal(map(bits,bad))
    assert dual(B,Work())==minimal(bits(t)for t in range(2**n)if all(t&d for d in bad))
    return bad
assert 14 in (D:=small(4,[0,14,15,3])) and 15 not in D
r=Random(384)
for i in range(80):
    n=4+i%3
    small(n,r.sample(range(1<<n),r.randint(2,28 if n>=5 else 16)))
print('matched',81)
w=Work();B=targets();A=dual(B,w)
assert dual(A,Work())==B
print(len(B),len(set.union(set(),*B)),len(A),Counter(map(len,A)),w)
