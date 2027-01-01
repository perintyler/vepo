from itertools import product
from collections import Counter
from math import log2
ops=0
def step():
    global ops
    assert ops<440000
    ops+=1
for b in range(1,5):
    # Pay one bit per incident row and column.
    for U in range(1,1<<(b*b)):
        step()
        rows={i//b for i in range(b*b) if U>>i&1}
        cols={i%b for i in range(b*b) if U>>i&1}
        assert len(rows)+len(cols)>=log2(1+U.bit_count())
    print('grid',b,ops)
# Null simulations with exact integer probabilities for an adaptive two by two grid.
actions=((0,1),(2,3),(0,2),(1,3))
for T in (2,4,6,8):
    count=0
    totals=[0]*4
    for z in range(4**T):
        step()
        counts=[0]*4
        Z=[1]*4
        winner=[None]*4
        guess=[0]*4
        for t in range(T):
            a=max(range(4),key=lambda q:(sum(guess[h] for h in actions[q]),-counts[q],-q))
            counts[a]+=1
            for j,h in enumerate(actions[a]):
                sign=2*((z>>(2*t+j))&1)-1
                guess[h]+=sign
            for h in range(4):
                active=winner[h] is None and h in actions[a]
                Z[h]*=2+((2*((z>>(2*t+actions[a].index(h)))&1)-1 if active else 0))
                if active and counts[a]==2:winner[h]=a
        count+=1
        for a,Q in enumerate(actions):
            x=sum(Z[h] for h in Q)-len(Q)*2**T
            totals[a]+=x*x
    # D=2. At most D*(threshold−1)+1 samples before stopping.
    for x in totals:assert x*4**3<=count*4**T*2*(5**3-4**3)
    print('second moments',T,totals,ops)
