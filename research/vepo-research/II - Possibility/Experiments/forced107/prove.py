from group import Groups,direct,digit,bits,Counter,Router
from functools import cache
from guarded_reach import union
from random import Random

def never(t,U,x,w):
    @cache
    def some(u):
        w['cofactor']+=1
        assert w['cofactor']<=5000000
        if u<2:return u
        i,l,h=t.d.nodes[u]
        if U&digit(i):return some(h if x&digit(i) else l)
        return some(l) or some(h)
    return sum(b for b in bits(U) if not some(t.primary_reads[b.bit_length()-1]))

def conflict(t,U,x,w):
    unknown=never(t,U,x,w)
    piv={}
    for j in bits(unknown):
        r=t.forms.get(j,0)^j
        b=j
        while True:
            w['rows']+=1
            assert w['rows']<=1000000
            free=r&~U
            if not free:
                if (r&x).bit_count()%2:return b,r
                break
            a=free&-free
            if a not in piv:
                piv[a]=(b,r)
                break
            c,v=piv[a]
            b^=c
            r^=v
    return None

def witness(t,x,w):
    assert t.cells is None
    y=t.anchor(t.route(b'main',x))
    masks=direct(t,t.g,t.m,x)
    assert not masks[t.ids[b'main']]&(x^y)
    active=[m for m in masks if m&(x^y)]
    U=union(active)
    w['probes']+=1
    w['maxU']=max(w['maxU'],U.bit_count())
    pair=conflict(t,U,x,w)
    if pair:
        rows,r=pair
        v=rows
        assert rows and not rows&~never(t,U,x,w)
        for j in bits(rows):v^=t.forms.get(j,0)
        assert r==v and not r&~U and (v&x).bit_count()%2
        return x,y,len(active),U,rows,r

def test():
    t=Router(2,{b'main':0,b'side':1},[[],[]],[1,2],{2:1},False)
    t.g,t.m=[[],[]],[1,2]
    for x in range(4):assert not witness(t,x,Counter())
    t=Router(3,{b'main':0,b'a':1,b'b':2},[[],[],[]],[3,5,6],{4:3},False)
    t.g,t.m=[[],[],[]],[3,5,6]
    for x in range(8):
        anchors=list(map(t.anchor,range(t.size)))
        fits=any(all(not m&(x^y) or not m&(x^z) for m in t.m) for y in anchors for z in anchors)
        assert fits==(not witness(t,x,Counter()))

if __name__=='__main__':
    test()
    for tag in ['402','513','604','615']:
        t=Groups(tag)
        U=(1<<t.d.n)-1
        rng=Random(10701)
        w=Counter()
        wit=None
        for x in [t.witness,0,U]+[rng.getrandbits(t.d.n) for j in range(93)]:
            if t.d.visits>=7500000:break
            wit=witness(t,x,w)
            if wit:break
        print(tag,wit,w,t.d.visits,flush=True)
