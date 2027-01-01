from collections import Counter
from split import optimize_linked
from linked import linked_difference
for p in ([(i,'a','b') for i in range(5)]*2, [(i,'','a') for i in range(5)]*2, [(i,'a','a') for i in range(5)]*2):
    for mode in ('zero','complement','edges','both'):
        c=Counter()
        try:
            q=optimize_linked(p,3,strategy=mode,work=c,max_states=10000)
            assert linked_difference(p,q) is None
            status='pass'
        except OverflowError:status='abstain'
        print(p[0],mode,status,c)
