from search import candidates
from collections import Counter
from itertools import product
def kills(t,u,choice):
    for h,w in enumerate((t,u),1):
        active=set()
        for x in w:
            if not any(i!=x and d==(h if i in active else 0) for i,d in enumerate(choice)):return False
            active.symmetric_difference_update({x})
    return True
C=Counter()
for t,u in candidates():
    proof=next((v for v in product(range(3),repeat=4) if kills(t,u,v)),None)
    if not proof and C['escaped']<4:print(t,u)
    if proof:C['killed']+=1
    else:C['escaped']+=1
print(C)
