from first import frontier
def best(t,us,d):
    if min(t)==max(t):return (1,"Plan.leaf")
    if d==0:return (100,"BAD")
    choices=[]
    for i in us:
        rest=[j for j in us if j!=i]
        a,b=(tuple(v for x,v in enumerate(t) if x>>us.index(i)&1==y) for y in range(2))
        u,l=best(a,rest,d-1)
        v,r=best(b,rest,d-1)
        choices.append((u+v,f"(.ask {i} {l} {r})"))
    return min(choices)
for d in (4,5):
    print(best(tuple((2010131199>>x)&1 for x in range(32)),list(range(5)),d)[1])

