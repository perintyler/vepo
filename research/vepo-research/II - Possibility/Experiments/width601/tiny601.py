from pack601 import *
rng=Random(601)
w=Work()
for k in range(120):
    d=Diagram(8)
    F=Counter()
    for i in range(20):
        mask=rng.randrange(1,256)
        F[d.cube(mask,rng.randrange(256)&mask)]+=rng.randint(-7,8)
    a=Packed(d,w)
    y,r=a.build(F)
    b=Layer(d,Work())
    z,s=b.build(F)
    assert (y,r)==(z,s) and a.nodes==b.nodes
    for x in range(256):
        u=r
        c=y
        while u:
            i,l,h,delta=a.nodes[u]
            if x>>(i-1)&1:c+=delta
            u=h if x>>(i-1)&1 else l
        assert c==direct(d,F,x)
print('signed',120*256,dict(w))
