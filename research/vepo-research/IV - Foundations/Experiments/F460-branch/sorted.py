from itertools import product
template=[(1,1),(1,2),(2,3)]
for i,j in product(range(3),repeat=2):
    q,r=divmod(i+j+1,3)
    target=tuple(4**q*x for x in template[r])
    a,b=template[i]
    c,d=template[j]
    x,y=sorted((b*d,a*d+b*c))
    if i+j==3:
        if i>j:a,b,c,d=c,d,a,b
        x,y=sorted((b*c,a*c+b*d))
    print(i,j,(x,y),target)
    assert x+y>=sum(target) and y>=target[1]
ends=((4,4),(5,2),(2,5),(4,1),(1,4))
def sep(v):
    x,y=v
    return x+y,x
def test(v):
    x,y=v
    assert x<=8 and y<=6 and x+y<=12
for v in ends:test(sep(v))
for x,y in ((2,1),(1.5,1.5)):
    for a,b in ends:assert a*x+b*y<=12
    for i,j in product((1,-1),repeat=2):
        u,v=(x,y)[::i]
        for w in ((u+2*v,2*u),(2*u+v,u)):
            test(sep(w[::j]))
print('verified templates and spine')
