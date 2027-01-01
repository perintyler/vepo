from fractions import Fraction as F
from math import comb
inputs=[7,11,13,14,20,24] # all triples among 0..3 and pairs 24,34
for i in range(5):
    inputs.extend([1<<i]*(4-sum((x>>i)&1 for x in inputs)))
assert len(inputs)==10 and all(sum((x>>i)&1 for x in inputs)==4 for i in range(5))
assert all(any(x&y==y for x in inputs) for y in [12,20,24])
assert not any(x&28==28 for x in inputs)
assert not any(x&15==15 for x in inputs)
charge=2**10*8+32*5*5*10*2+512*5
assert charge<120000
bad={}
for mask in range(32):
    invalid=False
    for i in range(5):
        if mask>>i&1:
            component=1<<i
            for _ in range(5):
                for x in inputs:
                    if component&x:
                        component|=mask&x
            if not any(x&component==component for x in inputs):
                invalid=True
    bad[mask]=invalid
assert bad[28] and bad[15]
labels=[0]*(1<<10)
counts=[0]*11
for state in range(1,1<<10):
    bit=state.bit_length()-1
    labels[state]=labels[state^(1<<bit)]|inputs[bit]
    if bad[labels[state]]:
        counts[state.bit_count()]+=1
assert counts[:2]==[0,0] and counts[2]>0
print(counts)
for d in [8,32,128,512,2048]:
    loss=sum(c*F((d-1)**(10-i),d**10) for i,c in enumerate(counts))
    p=1-F(d-1,d)**4
    assert loss<=F(comb(10,2),d*d)
    print(d,float(p),float(loss),float(loss/p**2))
print('charged',charge)
