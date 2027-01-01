from itertools import product,combinations,combinations_with_replacement
from math import log2,prod
from fractions import Fraction as F

used=0
def reserve(n):
    global used
    assert used+n<=180000
    used+=n
def char(a,i): return (-1)**((a&i).bit_count()%2)
def twist(a): return (-1)**((a&(a>>1)&0x5555).bit_count()%2)
squares={i*i%11 for i in range(1,11)}
H=[[1]*12]+[[1]+[1 if (j-i)%11 in squares else -1 for j in range(11)]
            for i in range(11)]
C=[row[1:9] for row in H]
D=[[b*char(a,z) for z in range(8)] for a in range(1,8) for b in (-1,1)]

# Exact common denominator 90.
reserve(2**16+26)
batches=[]
for rows,weight,single in [(C,4,True),(D,3,False)]:
    for row in rows:
        B=sum(1<<(2*i+j) for i,j in product(range(8),range(2))
              if row[i]*(-1 if single and j else 1)<0)
        assert B.bit_count()==8
        batches.append((B,weight))
assert len(set(k for k,_ in batches))==26 and sum(w for _,w in batches)==90
peaks=[0]*17
for mask in range(1,2**16):
    hit=sum(w for B,w in batches if (B&mask).bit_count()==1)
    k=mask.bit_count()
    if k==1: assert hit==45
    if k==2: assert hit==48
    peaks[k]=max(peaks[k],hit)
assert max(peaks)==48
print('16',peaks,'bits',sum(w/90*log2(90/w) for _,w in batches))

def moment(rows,indices):
    return F(sum(prod(row[i] for i in indices) for row in rows),len(rows))

reserve(16*16+8+8**2*16+8**3*16)
W=[sum(twist(a)*char(a,i) for a in range(1,16)) for i in range(16)]
assert max(map(abs,W))==5
for z in range(8): assert moment(C,[z])==moment(D,[z])==0
for z,y in product(range(8),repeat=2):
    for t in range(16):
        numerator=8*moment(C,[z,y])*(15 if t==0 else -1)+7*moment(D,[z,y])
        assert numerator==(127 if z==y and t==0 else -1)
peak=0
for zs in product(range(8),repeat=3):
    for t in range(16):
        value=8*moment(C,zs)*W[t]+7*moment(D,zs)
        assert abs(value)*3<=128
        peak=max(peak,abs(value))
print('128',peak,'support',12*15+14,'uniform minimum',254)

# n=64 Sylvester. Signs on all 64 rows including first, moments via xor.
reserve(64*64+41664)
T=[sum(twist(a)*char(a,i) for a in range(64)) for i in range(64)]
assert set(T)=={-8,8}
triples=max(3*64+T[i]+T[j]+T[k]-3*T[i^j^k]
            for i,j,k in combinations(range(64),3))
assert triples<=4*64
print('64 triple rows',triples//8,'relative imbalance',F(max(abs(t-1) for t in T),63))
print('charged',used)
