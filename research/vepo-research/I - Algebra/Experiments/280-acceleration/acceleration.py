"""Maximum full-sum acceleration across verified winning route families."""
from collections import Counter,defaultdict

from deadlines import frequency
from progress import _bits


def extend(source,destination,files,work):
    """Pointwise maximum over paths, keyed by file, with -1 for total height."""
    finish = work+max((source.get(f,0) for f in files),default=0)
    for f,n in source.items():
        destination[f] = max(destination.get(f,0),n)
    destination[-1] = max(destination.get(-1,0),finish)
    for f in files:
        destination[f] = max(destination.get(f,0),finish)


def bypass(left,right):
    """Longest chain at a join with the joining job omitted."""
    if len(left)>len(right):
        left,right = right,left
    return max(left.get(-1,0),right.get(-1,0),
               max((x+right.get(f,0) for f,x in left.items() if f!=-1),default=0))


def accelerate(region,caps=None):
    """Default to full durations. With a cap map, omitted jobs have zero cap."""
    if caps is None:
        caps = region.prices
    if any(e not in region.prices or type(v) is not int or not 0<=v<=region.prices[e]
           for e,v in caps.items()):
        raise ValueError("grant exceeds duration")
    if region.graph is None:
        raise ValueError("no winning route")
    _,m,w,_ = region.graph
    common = set(caps)
    groups = defaultdict(list)
    backward,forward = {},defaultdict(dict)
    terminal = (float('inf'),)
    for i,f in enumerate(region.parts):
        count,hits = frequency(f.nodes,f.root)
        total = Counter()
        backward[i,f.root] = {}
        for k in range(f.root,1,-1):
            for e,c in f.nodes[k][1]:
                job = region.origin.get(e,terminal)
                files = tuple(_bits(m[e]))
                groups[job].append((i,c,k,files,w[e]))
                extend(backward[i,k],backward.setdefault((i,c),{}),files,w[e])
        for e,n in hits.items():
            if e in region.origin:
                total[region.origin[e]] += n
        common.intersection_update(e for e,n in total.items() if n==count)

    chosen = {}
    shift = 0
    for job in sorted(groups):
        step = 0
        if job in common:
            step = min(caps[job],min(region.points[i][1]-shift-
                                     bypass(forward[i,c],backward[i,k])
                                     for i,c,k,files,w0 in groups[job]))
            if step<0:
                raise ValueError("inconsistent span certificate")
            if step:
                chosen[job] = step
                shift += step
        for i,c,k,files,w0 in groups[job]:
            extend(forward[i,c],forward[i,k],files,w0-step)
    for i,f in enumerate(region.parts):
        if forward[i,f.root].get(-1,0)!=region.points[i][1]-shift:
            raise ValueError("translation failed")
    return chosen,dict(common=len(common),occurrences=sum(map(len,groups.values())),total=shift)
