from cover import project,keys,solve
from random import Random
import unittest


def encode(sets,k):
    n=len(sets)
    shifts=list(range(n,2*n))
    D=sum(shifts)
    tail=['0']*(k*(D+1))
    for j in range(k):
        for s,subset in zip(shifts,sets):
            tail[(j+1)*(D+1)-s-1]=str(int(j in subset))
            tail[(j+1)*(D+1)-(D-s)-1]='1'
    w=''.join(tail)
    return n,[(i,'0','0'*(1+s)) for i,s in enumerate(shifts)]+[(0,w,w)],[
        n+(j+1)*(D+1) for j in range(k)]


def check(n,blocks,ranks):
    ids,profiles,work=project(n,blocks,ranks)
    control={}
    for x in range(1<<n):
        mask=sum(ids[k] for k in keys(blocks,ranks,x) if k in ids)
        if mask:
            item=x.bit_count(),x
            control[mask]=min(item,control.get(mask,item))
    assert control==profiles
    out=[]
    for r in range(n):
        witness,greedy,visits=solve(ids,profiles,r)
        sets=[k for k,(c,x) in profiles.items() if c<=r]
        full=(1<<len(ids))-1
        # Independent breadth-first search on unions of any available profiles.
        layer={0}
        checks=0
        for cost in range(len(ids)+1):
            if full in layer:
                assert witness is not None and cost==len(witness)
                break
            checks+=len(layer)*len(sets)
            assert checks<=3000000
            layer={s|k for s in layer for k in sets}
            assert len(layer)<=50000
        else:
            assert witness is None
        if witness is not None:
            assert all(x.bit_count()<=r for x in witness)
            assert set(ids)<=set().union(*(keys(blocks,ranks,x) for x in witness))
        out.append((witness,greedy,visits))
    return dict(n=n,ranks=ranks,count=len(ids),profiles=len(profiles),work=work,plans=out)


def tiny():
    rng=Random(716)
    for _ in range(30):
        n=rng.randrange(1,6)
        def word():
            return ''.join(rng.choices('abc',k=rng.randrange(4)))
        blocks=[(rng.randrange(n),word(),word()) for _ in range(rng.randrange(1,8))]
        yield n,blocks,list(range(1,rng.randrange(2,5)))


class TestCover(unittest.TestCase):
    def test_tiny(self):
        for data in tiny():
            check(*data)

    def test_greedy(self):
        row=check(*encode([{0,1,2,3},{0,1,4},{2,3,5}],6))
        w,g,_=row['plans'][1]
        self.assertEqual((len(w),len(g)),(2,3))

    def test_rare(self):
        n=96
        ids,p,w=project(n,[(i,'','a') for i in range(n)],[95])
        self.assertIsNone(solve(ids,p,94)[0])
        self.assertEqual(solve(ids,p,95)[0],((1<<95)-1,))
