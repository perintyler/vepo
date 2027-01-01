"""Direct all-world coverage and two damaged-only recursions."""
from collections import Counter
from functools import cache


def check(width, losses, color):
    all_paths = (1<<width)-1
    attempts = 0

    @cache
    def works(worlds, acquired, t, mode):
        nonlocal attempts
        attempts += 1
        assert attempts <= 50000
        if t==0:
            return len(worlds)==1 and (mode=="find" or not (all_paths & ~worlds[0] & ~acquired))
        for q in range(1,all_paths+1):
            branches = {}
            for f in worlds:
                outcome = color(q,f) if q & f else None
                branches.setdefault(outcome,[]).append(f)
            if all(works(tuple(fs), acquired|q if c is None else acquired, t-1,
                         "find" if mode=="ready" and c is not None else mode)
                   for c,fs in branches.items()):
                return True
        return False

    def depth(mode):
        worlds = losses+(0,) if mode=="pay" else losses
        return next(t for t in range(width+2) if works(worlds,0,t,mode))

    a,b,c = map(depth,("find","ready","pay"))
    assert a<=b<=a+1 and b+1==c
    return a,b,c


def partitions(n, prefix=()):
    if len(prefix)==n:
        yield prefix
    else:
        for i in range(max(prefix,default=-1)+2):
            yield from partitions(n,prefix+(i,))


if not __debug__:
    raise SystemExit("enable assertions")
three = (1,2,4)
for tag,signal,expected in (
    ("stable",lambda q,f:f==1,(1,1,2)),
    ("fading",lambda q,f:q==3 and f==1,(1,2,3)),
    ("fading without extra path",lambda q,f:q==3 and f==1,(1,1,2)),
):
    actual=check(3 if "without" in tag else 4,three,signal)
    print(tag,actual)
    assert actual==expected

losses = (3,5,6,24,40,48)
dist = Counter()
for palette in partitions(6):
    depth,ready,full = check(6,losses,lambda q,f:palette[losses.index(f)])
    assert depth==ready
    dist[len(set(palette)),full]+=1
print("stable partitions by (colors,total calls)",sorted(dist.items()))
assert sum(dist.values())==203 and dist[2,3]==25 and dist[2,4]==6
