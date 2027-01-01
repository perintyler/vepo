"""All minimal unsafe sets of unit reductions off a verified frontier."""
from collections import Counter
from deadlines import compile_caps


from crosscost import score
from progress import _bits
from tieboxes import boxes,holes


def expand(region,flags,old,root):
    """Copy just this accepted reverse language, identifying each handle with a vertex."""
    _,m,w,_ = region.graph
    live = {root}
    for k in range(root,1,-1):
        if k in live:
            live.update(c for e,c in old[k][1])
    ps,mm,ww,tags = [],{},{},{}
    vertex = {1:-1}
    for j in sorted(live-{1}):
        pending = []
        for edge,i in old[j][1]:
            a = vertex[i]
            pending.append((a,m[edge],w[edge],0))
            mark = flags.get(region.origin.get(edge))
            if mark:
                mid = len(ps)
                ps.append([a])
                mm[a,mid],ww[a,mid] = 0,0
                tags[a,mid] = 0
                pending.append((mid,m[edge],w[edge]-1,mark))
        vertex[j] = b = len(ps)
        ps.append([a for a,_,_,_ in pending])
        for a,mask,duration,tag in pending:
            mm[a,b],ww[a,b],tags[a,b] = mask,duration,tag
    return ps,mm,ww,tags


class Decisions:
    """Ordinary decision nodes for escape and zero-suppressed ones for minimal models."""
    def __init__(self,jobs,limit=100000,operations=2000000):
        self.jobs = jobs
        self.nodes = [(0,0,0),(0,1,1)]
        self.index = {}
        self.limit = limit
        self.operations = operations
        self.cache = {}

    def node(self,x,a,b,*,sets=False):
        if (not sets and a==b) or (sets and b==0):
            return a
        if x<=max(self.nodes[a][0],self.nodes[b][0]):
            raise ValueError("unordered discount")
        key = x,a,b
        if key not in self.index:
            if len(self.nodes)>=self.limit:
                raise OverflowError("decision nodes")
            self.index[key] = len(self.nodes)
            self.nodes.append(key)
        return self.index[key]

    def memo(self,key,compute):
        if key not in self.cache:
            self.operations -= 1
            if self.operations<0:
                raise OverflowError("decision operations")
            self.cache[key] = compute()
        return self.cache[key]

    def either(self,a,b):
        if not a or a==b:
            return b
        if not b:
            return a
        if a==1 or b==1:
            return 1
        x,l,h = self.nodes[a]
        y,p,q = self.nodes[b]
        if y>x:
            return self.either(b,a)
        if x>y:
            p = q = b
        return self.memo(('or',a,b),lambda:self.node(x,self.either(l,p),self.either(h,q)))

    def exclude(self,sets,rule):
        """Retain explicit subsets on which the Boolean rule is false."""
        if not sets or rule==1:
            return 0
        if not rule:
            return sets
        x,l,h = self.nodes[sets]
        y,p,q = self.nodes[rule]
        if y>x:
            return self.exclude(sets,p)
        if x>y:
            p = q = rule
        return self.memo(('exclude',sets,rule),
                         lambda:self.node(x,self.exclude(l,p),self.exclude(h,q),sets=True))

    def minima(self,r):
        if r<2:
            return r
        x,l,h = self.nodes[r]
        return self.memo(('min',r),
                         lambda:self.node(x,self.minima(l),self.exclude(self.minima(h),l),sets=True))

    def size(self,r):
        if r<2:
            return r
        _,l,h = self.nodes[r]
        return self.memo(('size',r),lambda:self.size(l)+self.size(h))

    def accepts(self,r,mask):
        while r>=2:
            x,l,h = self.nodes[r]
            r = h if mask&x else l
        return bool(r)

    def withhold(self,r):
        """Minimum number of permissions to withhold to make escape false."""
        if r<2:
            return None if r else 0
        def solve():
            x,l,h = self.nodes[r]
            left,right = self.withhold(l),self.withhold(h)
            choices = ([] if left is None else [left|x])+([] if right is None else [right])
            return min(choices,key=lambda z:(z.bit_count(),z),default=None)
        return self.memo(('block',r),solve)


def obstructions(region,*,terms=100000,checks=2000000):
    jobs = sorted(e for e,w in region.prices.items() if w and e not in region.used)
    flags = {e:1<<i for i,e in enumerate(jobs)}
    dd = Decisions(jobs,terms,checks)
    if not jobs or region.graph is None:
        return dd,0,0,{}
    ps,m,w,_ = region.graph
    low = {e:v-int(region.origin.get(e) in flags) for e,v in w.items()}
    top = sum(w.values())
    cap = top,top,score(Counter(f for z in m.values() for f in _bits(z)))
    gaps = holes(region.points,cap)
    old,heads,screen = boxes(ps,m,low,gaps+region.points)
    live = set(heads)
    eligible = set()
    for k in reversed(range(2,len(old))):
        if k in live:
            for e,child in old[k][1]:
                live.add(child)
                eligible.add(region.origin.get(e))
    flags = {e:f for e,f in flags.items() if e in eligible}
    stats = Counter()
    available = dict(states=100000,terms=2000000,moves=250000)
    weak = strong = 0
    for ix,(root,(b,h,_)) in enumerate(zip(heads,gaps+region.points)):
        if root<2:
            continue
        ps,m,w,tags = expand(region,flags,old,root)
        nodes,(r,),usage = compile_caps(ps,m,w,[(b,h)],limit=available['states'],
                                        terms=available['terms'],moves=available['moves'])
        for key,amount in zip(('states','moves','terms'),usage):
            stats[key] += amount
            available[key] -= amount
        empty,rules = [False,True],[0,0]
        for _,row in nodes[2:]:
            absent = False
            rule = 0
            for e,k in row:
                flag = tags[e]
                if flag:
                    child = dd.node(flag,0,1 if empty[k] else rules[k])
                else:
                    absent |= empty[k]
                    child = rules[k]
                rule = dd.either(rule,child)
            empty.append(absent)
            rules.append(rule)
        if ix<len(gaps):
            weak = dd.either(weak,rules[r])
        strong = dd.either(strong,rules[r])
    return dd,weak,strong,dict(stats,eligible=len(flags),screen=screen)


def minimal_sets(dd,rule):
    """Yield bit masks lazily. Output may be exponential."""
    pending = [(dd.minima(rule),0)]
    while pending:
        k,mask = pending.pop()
        if k==1:
            yield mask
        elif k:
            x,a,b = dd.nodes[k]
            pending.append((b,mask|x))
            pending.append((a,mask))
