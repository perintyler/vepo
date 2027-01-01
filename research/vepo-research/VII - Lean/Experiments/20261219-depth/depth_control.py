"""Topologically enumerate extensions including disconnected roots."""
from itertools import combinations_with_replacement as words, product
from bank_control import rows,winner

def old(d):
    g = {2:[]}
    for x in (0,1):
        t = 2
        for i in range(d-1,0,-1):
            g[3+2*i+x] = [t]
            t = 3+2*i+x
        g[x] = [t]
    return g

def all_small(d):
    top = tuple(range(20,20+d+1))
    labels = (0,1)+top
    count = 0
    for masks in product(*(range(1<<(i+2)) for i in range(len(top)))):
        extra = {v:[x for j,x in enumerate(labels[:i+2]) if z&(1<<j)]
                 for i,(v,z) in enumerate(zip(top,masks))}
        left,right = (rows({**old(k),**extra}) for k in (d,d+1))
        for n in (2,3):
            for w in words(labels,n):
                def answer(g):
                    p = winner(g,w)
                    return p[1] if p else None
                assert answer(left)==answer(right)
                count += 1
    return count

def threshold(d):
    a = 0
    extra = {}
    for j in range(100,100+d+1):
        extra[j]=[a]
        a=j
    top = a+1
    extra[top]=[a,1]
    w = [0]+[top]*(d+1)
    for k,target in [(d,2),(d+1,0)]:
        g = rows({**old(k),**extra})
        assert winner(g,w)[1]==target
        assert 0 in g[top]
        assert winner(g,[0]+[top]*d)[1]==0

if __name__=="__main__":
    print("below threshold",sum(map(all_small,(1,2))))
    for d in range(1,26):
        threshold(d)
    print("25 exact switches, one fewer repetition masks them")
