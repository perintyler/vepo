"""All per-position possible bytes under exact length balance, with arbitrary holes."""
from collections import Counter
from math import lcm


class Sums:
    def __init__(self, small=frozenset({0}), d=0, bands=None):
        self.small=small
        self.d=d
        self.bands=bands

    def __contains__(self,x):
        if not self.d:
            return x in self.small
        pair=self.bands.get(x%self.d)
        return pair is not None and pair[0]<=x<=pair[1]

    def extend(self,choices,d):
        if choices=={0}:
            return self
        groups={}
        if not self.d:
            points=frozenset(x+v for v in choices for x in self.small)
            if not d:
                return Sums(points)
            ranges=((x,x) for x in points)
        else:
            assert d==self.d
            ranges=((l+v,r+v) for v in choices for l,r in self.bands.values())
        for l,r in ranges:
            a,b=groups.get(l%d,(l,r))
            groups[l%d]=min(a,l),max(b,r)
        return Sums(None,d,groups)


def supports(excesses,D):
    sizes=Counter()
    d=0
    tables=[Sums()]
    for menu in excesses:
        w=max(menu)
        sizes[w]+=1
        if not d and w and sizes[w]>=D+2*(w-1):
            d=w
        tables.append(tables[-1].extend(menu,d))
    return tables


def placements(pre,post,need):
    """Yield disjoint inclusive (start, end, stride) triples for prefix excesses."""
    if not pre.d:
        for x in pre.small:
            if need-x in post:
                yield x,x,1
    elif not post.d:
        for y in post.small:
            if need-y in pre:
                yield need-y,need-y,1
    else:
        period=lcm(pre.d,post.d)
        for r in range(period):
            a=pre.bands.get(r%pre.d)
            b=post.bands.get((need-r)%post.d)
            if a and b:
                lo=max(a[0],need-b[1])
                hi=min(a[1],need-b[0])
                lo+=(r-lo)%period
                hi-=(hi-r)%period
                if lo<=hi:
                    yield lo,hi,period


def hull(menus,length,stats):
    """None for no balanced choice, else one bitmask of possible bytes per position."""
    if any(not menu for menu in menus):
        return None
    minima=[min(map(len,site)) for site in menus]
    excess=[{len(w)-m for w in site} for m,site in zip(minima,menus)]
    B=length-sum(minima)
    if not 0<=B<=sum(map(max,excess)):
        return None
    D=max(map(max,excess),default=0)
    left=supports(excess,D)
    if B not in left[-1]:
        return None
    right=supports(excess[::-1],D)[::-1]
    period=lcm(left[-1].d or 1,right[0].d or 1)
    starts=0
    result=[0]*length
    events={}
    for i,site in enumerate(menus):
        for w in site:
            need=B-len(w)+minima[i]
            if not w or need<0:
                continue
            for lo,hi,stride in placements(left[i],right[i+1],need):
                stats['runs']+=1
                stats['placements']+=(hi-lo)//stride+1
                stats['bytes']+=len(w)
                for j,c in enumerate(w,starts):
                    pos=lo+j
                    if lo==hi:
                        result[pos]|=1<<c
                    else:
                        assert stride==period
                        a=events.get(c)
                        if a is None:
                            a=events[c]=[0]*length
                        a[pos]+=1
                        if hi+j+period<length:
                            a[hi+j+period]-=1
        starts+=minima[i]
    for c,a in events.items():
        stats['sweep']+=length
        for j in range(length):
            if j>=period:
                a[j]+=a[j-period]
            if a[j]:
                result[j]|=1<<c
    assert all(result)
    return result
