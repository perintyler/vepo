from series739 import Series,Reform,order,precision,memory
from full741 import cases,Nearest,Work,scope

def setup():
    key=((80,64),7)
    args=next(args for k,args in cases() if k==key)
    ix=Nearest(*args)
    assert ix.count==1 and ix.distance==59
    d,u,v=ix.select(0,Work())
    star={j for j,a in ix.obs.items() if 668 in scope(a)}
    assert not star&d and not star&ix.active
    assert scope(ix.obs[606])=={668}
    return args,ix,d,{i for i in u if u[i]!=v[i]},star

def pins(ix,d,star,y,freeze):
    yes={606}
    no=set()
    (yes if y else no).add(647)
    if freeze:
        yes.update(d)
        no.update(ix.obs.keys()-d-star)
    return yes,no
if __name__=='__main__':
    args,ix,d,p,star=setup()
    precision(1)
    a=Reform(args)
    seq=order(a)[0]
    for freeze in (False,True):
        for y in (False,True):
            memory()
            z=Series(seq)
            yes,no=pins(ix,d,star,y,freeze)
            print("control",freeze,y,z.finish(z.prepare(a,seq,yes,no)),dict(z.w))
    z=Series(seq)
    print("absent",z.finish(z.prepare(a,seq,set(),{606})),dict(z.w))
