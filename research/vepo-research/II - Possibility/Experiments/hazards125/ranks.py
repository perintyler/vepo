from special import *
for m in range(1,5):
    n=m*2
    f=Family(fixture=([[] for _ in range(m)],[3<<(2*i) for i in range(m)],n))
    d=Merged(f,0,f.U,Limited())
    d.events()
    assert max(map(len,d.words()))==m
    print('disjoint',m,d.w)
for tag in hard:
    f,L,lo,x=data(tag)
    d=Merged(f,L,x,Limited())
    @cache
    def least(u):
        if u<2:return (0 if u==0 else 10000)
        j,a,b=d.nodes[u]
        return min(least(a),1+least(b))
    print(tag,d.support[d.u].bit_count()-least(d.u),'support',d.support[d.u].bit_count(),'min',least(d.u))
    print('increments',sorted(Counter(f.cost(x^j)-L for j in bits(d.support[d.u])).items()))
    print('H positions',[(j.bit_length(),i) for i,j in enumerate(d.order) if j&d.H])
    print('loss bound',sum(f.cost(x^j)-L for j in bits(d.H)))
    del d
    gc.collect()
