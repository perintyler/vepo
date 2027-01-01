from fixed381 import *
from random import Random
r=Random(381)
def check(L,R):
    M=patterns(L,R,Work())
    words=[{i for i,b in zip(sorted(L),bits)if b}for bits in product([0,1],repeat=len(L))]
    X=[S for S in words if valid(S,R)]
    failed=0
    for a in X:
        seen=[a]
        for b in sorted(X,key=lambda s:len(s^a)):
            if a==b:continue
            if any(s^a<=b^a and files(s^b,L)<=2 for s in seen):seen.append(b);continue
            failed+=1
            assert any(D<=a^b and all(abs(x)in a^b or (abs(x)in a)==(x>0)for x in F)for D,F in M)
    return len(X)**2,failed
L={i:{i}for i in range(1,5)}
R=[tuple(-i if b else i for i,b in zip(L,bits))for bits in product([0,1],repeat=4)if ''.join(map(str,bits))not in ['0000','1110','1001','1111']]
assert valid({1,4},R)
print("Sol",check(L,R))
pairs=miss=0
for j in range(80):
    L={i:{i}for i in range(1,5+j%4)}
    R=[tuple(sorted(i*r.choice([-1,1])for i in r.sample(sorted(L),r.randint(2,min(4,len(L))))))for k in range(j%16)]
    a,b=check(L,R);pairs+=a;miss+=b
print("pairs",pairs,miss)
