from bar import *
@cache
def seeds(L,V):
    step('state')
    if not L:return {0:0}
    R={}
    for i in bits(L):
        x,y=E[i]
        both=not ((V>>x)&1 or (V>>y)&1)
        v=w[x]+w[y]-d[i] if both else min(w[y] if V>>x&1 else 100,w[x] if V>>y&1 else 100)
        for k,z in seeds(L^(1<<i),V|(1<<x)|(1<<y)).items():
            step('branch')
            j=k|((1<<i) if both else 0)
            if j.bit_count()<=2:R[j]=min(R.get(j,10**6),v+z)
    return R
for L in T:
    row=seeds(L,0)
    table=sorted((cost,list(bits(q))) for q,cost in row.items())
    print(L,table,C)
    assert table[0][1]==[0,2 if L==511 else 1] and table[0][0]<table[1][0]

