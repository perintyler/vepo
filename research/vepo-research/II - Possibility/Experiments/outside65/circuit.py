from collections import Counter, defaultdict
from functools import lru_cache

def bits(mask):
    while mask:
        bit = mask & -mask
        yield bit
        mask -= bit

def project(domains, boxes, costs, work, extra):
    if not 0 <= extra <= 32: raise ValueError
    def charge(key, n, limit):
        work[key]+=n
        if work[key]>limit: raise OverflowError(key)

    def trim(items):
        best={}
        for c,v in items: best[c]=max(v,best.get(c,0))
        if not best: return ()
        low=min(best)
        out=[]
        for c in sorted(best):
            if c>low+extra: break
            if not out or best[c]>out[-1][1]: out.append((c,best[c]))
        charge('retained',len(out),300000)
        return tuple(out)

    def combine(left,right):
        charge('pairs',len(left)*len(right),5000000)
        return trim((a+b,x*y) for a,x in left for b,y in right)

    inside=[(),((0,1),)]
    graph=[(),()]
    def node(kind,payload,front):
        if not front: return 0
        charge('nodes',1,100000)
        graph.append((kind,payload))
        inside.append(front)
        return len(graph)-1

    def join(a,b):
        if not a or not b: return 0
        if a==1: return b
        if b==1: return a
        return node('and',(a,b),combine(inside[a],inside[b]))

    def alternative(children):
        kids=tuple(k for k in children if k)
        if len(kids)==1: return kids[0]
        return node('or',kids,trim(r for child in kids for r in inside[child]))

    def leaf(p,rows):
        return node('leaf',(p,rows),trim((c,m.bit_count()) for c,m in rows))
    def profiles(p, domain, predicates):
        # For a fixed set of active exclusions and a cost threshold,
        # union all realizing menus. This maximizes local cardinality.
        active = {0: 0}
        records = defaultdict(list)
        prices = ((costs[p][b.bit_length() - 1], b) for b in bits(domain))
        for price, b in sorted(prices):
            hit = sum(1 << i for i, s in enumerate(predicates) if s & b)
            charge("profiles", len(active), 500_000)
            for old, chosen in tuple(active.items()):
                key = old | hit
                active[key] = active.get(key, 0) | chosen | b
                mask = active[key]
                records[key].append((price, mask))
        return {key: leaf(p, rows) for key, rows in records.items()}

    def propagate(d, constraints):
        while True:
            remain = set()
            changed = False
            for box in constraints:
                charge("visits", len(box), 4_000_000)
                if any(not d[p] & s for p, s in box):
                    continue
                rest = tuple((p, d[p] & s) for p, s in box if d[p] & ~s)
                if not rest:
                    return None
                if len(rest) == 1:
                    p, s = rest[0]
                    d[p] &= ~s
                    changed = True
                else:
                    remain.add(rest)
            constraints = tuple(sorted(remain))
            if not changed:
                return constraints

    @lru_cache(maxsize=1024)
    def solve(items, constraints):
        charge("states", 1, 50_000)
        d = dict(items)
        constraints = propagate(d, constraints)
        if constraints is None:
            return 0
        graph = defaultdict(set)
        freq = Counter()
        for box in constraints:
            for p, _ in box:
                graph[p].update(q for q, _ in box)
                freq[p] += 1

        out = 1
        for p in list(d):
            if p not in graph:
                out = join(out, profiles(p, d.pop(p), [])[0])
        if not d:
            return out

        remain = set(d)
        parts = []
        while remain:
            todo = [min(remain)]
            part = set()
            while todo:
                p = todo.pop()
                if p in remain:
                    remain.remove(p)
                    part.add(p)
                    todo.extend(graph[p] & remain)
            parts.append(part)
        if len(parts) > 1:
            for part in parts:
                child = tuple((p, d[p]) for p in sorted(part))
                relevant = tuple(b for b in constraints if b[0][0] in part)
                out = join(out, solve(child, relevant))
            return out

        p = min(d, key=lambda v: (-freq[v], d[v].bit_count(), v))
        predicates, others, projections = [], [], []
        for box in constraints:
            pred = dict(box)
            if p in pred:
                predicates.append(pred.pop(p))
                projections.append(tuple(pred.items()))
            else:
                others.append(box)

        if len(predicates) > 4096:
            raise OverflowError("path incidence limit")
        options = profiles(p, d.pop(p), predicates)
        work["branches"] += 1
        child = tuple(sorted(d.items()))
        results = []
        for hit, front in options.items():
            # Once this menu can enter a box, the remaining paths must avoid
            # its projection. Otherwise the entire box becomes irrelevant.
            rest = set(others)
            rest.update(projections[b.bit_length() - 1] for b in bits(hit))
            results.append(join(front, solve(child, tuple(sorted(rest)))))
        return join(out, alternative(results))


    root=solve(tuple(enumerate(domains)),tuple(sorted(boxes))) if all(domains) else 0
    work['hits']=solve.cache_info().hits
    solve.cache_clear()
    scores=[[0]*len(row) for row in costs]
    if not root: return None, scores
    limit=inside[root][0][0]+extra
    outside=[()] * len(graph)
    outside[root]=inside[1]
    def send(child,ctx):
        if ctx:
            if outside[child]: work['merged']+=1
            outside[child]=trim(outside[child]+ctx)
    for i in reversed(range(2,len(graph))):
        ctx=outside[i]
        if not ctx: continue
        kind,data=graph[i]
        if kind=='and':
            a,b=data
            send(a,combine(ctx,inside[b]))
            send(b,combine(ctx,inside[a]))
        elif kind=='or':
            for child in data: send(child,ctx)
        else:
            p,rows=data
            for c,m in rows:
                charge('probes',len(ctx),2000000)
                v=m.bit_count()*max((x for t,x in ctx if c+t<=limit),default=0)
                for b in bits(m):
                    j=b.bit_length()-1
                    scores[p][j]=max(v,scores[p][j])
    return inside[root],scores
