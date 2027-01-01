from ideal import ideal_comparisons
from collections import Counter
from itertools import product
def duplicate(n,x,j,w):
    if not j:return [((x,1),w+w,w)]
    if j==n:return [((x,n),w,w+w)]
    return [((x,j),'',w),((x,j+1),w,'')]
def absent(n,x,j,w):
    if not j:return [((x,1),'',w)]
    if j==n:return [((x,n),w,'')]
    return [((x,j),w,''),((x,j+1),'',w)]
def emit(p,m):
    return ''.join(g[0] if len(g)==1 else g[1+int(g[0] in m)] for g in p)
def schema(p):
    return [(len(g[0]),) if len(g)==1 else (g[0],len(g[1]),len(g[2])) for g in p]
for sol in (False,True):
    C=Counter()
    for n in range(1,7):
        deps=[((x,i),(x,i-1)) for x in range(2) for i in range(2,n+1)]
        masks={(i,j):frozenset((x,t) for x,l in enumerate((i,j)) for t in range(1,l+1)) for i,j in product(range(n+1),repeat=2)}
        for (i,j),m in masks.items():
            if not sol:
                p=duplicate(n,0,i,'aba')+duplicate(n,1,j,'a')+[('ba',)]
                q=[('ab',)]+duplicate(n,1,j,'a')+duplicate(n,0,i,'aba')
            else:
                p=absent(n,0,i,'xyxyy')+[('xy',)]+absent(n,1,j,'xy')+[('yx',)]
                q=[('xyxy',)]+absent(n,1,j,'yx')+absent(n,0,i,'yxyyx')
            assert [v for v in masks.values() if emit(p,v)!=emit(q,v)]==[m]
            tests=ideal_comparisons(schema(p),schema(q),deps,work=C)
            assert m in tests
            C.update(cases=1,queries=len(tests),all=len(masks))
    print(sol,C)
