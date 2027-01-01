from contextual import distinguish,selectors,sweep
from pooled import profiles,project,join
from itertools import product
def promised(mux):
    n=2+mux
    def good(x):
        return bool(not (x[1+x[0]] if mux else any(x)))
    return ((True,0,*([0]*n)),)+tuple((good(x),1,*x) for x in product(range(2),repeat=n))
for left,right,ctx in (selectors(2),(promised(False),promised(True),selectors(2)[2])):
    print('witness',distinguish(left,right,ctx,3))
    c=profiles(ctx,3)
    for table in (left,right):
        p=profiles(table,3)
        print(len(table),p,project(p),project(join(p,c)),sweep(p,2))
