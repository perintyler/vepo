from effect_diagram import EffectDiagram,shift,UNIT,EMPTY
from order_blocks import Work
from math import prod

def join(z,factors,w):
    t=UNIT
    for i in sorted(factors,key=lambda n:z.top((n,0)),reverse=True):
        w.charge('join',1)
        t=z.product((i,0),t)
    return t

def factor(z,edge,w):
    assert edge[0]!=0
    parts={1:frozenset()}
    for n in sorted(z.reachable(edge)):
        i,l,h=z.nodes[n]
        right=parts[h[0]]
        if not l[0]:
            assert h[1]==0
            rest=z.make(i,EMPTY,UNIT)
            common=right
        else:
            left=parts[l[0]]
            common=left&right
            a=shift(join(z,left-common,w),l[1])
            b=shift(join(z,right-common,w),h[1])
            rest=z.make(i,a,b)
        assert rest[1]==0 and rest[0] not in common
        w.charge('cells',1+len(common),2000000)
        parts[n]=common|{rest[0]}
    out=parts[edge[0]]
    seen=set()
    for n in out:
        support={z.nodes[i][0] for i in z.reachable((n,0))}
        assert not seen&support
        seen.update(support)
    assert prod(z.sizes[i] for i in out)==z.sizes[edge[0]]
    assert shift(join(z,out,w),edge[1])==edge
    return out

def copy(z,edge,plain=False):
    d=EffectDiagram()
    image={0:EMPTY,1:UNIT}
    for n in sorted(z.reachable(edge)):
        i,l,h=z.nodes[n]
        value=lambda e:shift(image[e[0]],0 if plain else e[1])
        image[n]=d.make(i,value(l),value(h))
    return d,shift(image[edge[0]],0 if plain else edge[1])
