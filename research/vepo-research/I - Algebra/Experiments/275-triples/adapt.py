from pathlib import Path
p=Path(__file__).parent
s=(p/'pilot.py').read_text().replace('*,moves=', '*,incumbents=(),moves=')
s=s.replace('    pending = {-1:', '''    seeds = []
    for path in incumbents:
        last = -1
        work = span = 0
        times = {}
        counts = Counter()
        for v in path:
            if type(v) is not int or v<0 or v>end or last not in parents[v]:
                raise ValueError("invalid incumbent")
            a = last,v
            tags = tuple(_bits(masks[a]))
            counts.update(tags)
            work += weights[a]
            finish = max((times.get(f,0) for f in tags),default=0)+weights[a]
            span = max(span,finish)
            for f in tags:
                times[f] = finish
            last = v
        if last!=end:
            raise ValueError("incomplete incumbent")
        seeds.append((work,span,score(counts)))

    cheap = {end:0}
    for i in reversed(range(-1,end)):
        cheap[i] = min(cheap[j]+weights[i,j] for j,e in out[i])
    local = {e:score(z) for e,z in extra.items()}

    @lru_cache(maxsize=20000)
    def lower(i,counts):
        if not counts:
            return 0
        spend('arcs',arcs,len(out[i]))
        c = dict(counts)
        best = None
        for j,e in out[i]:
            trial = (dot(extra[e],c)+local[e]+
                     lower(j,tuple((f,c[f]) for f in width[j])))
            best = trial if best is None else min(best,trial)
        return best

    def discard(i,s):
        work = s.work+cheap[i]
        prices = [z for z in seeds if z[0]<=work]
        if not prices:
            return False
        q = s.pairs+lower(i,tuple(s.count.items()))
        prices = [z for z in prices if z[2]<=q]
        if not prices:
            return False
        spend('look',look,future[i].bit_count())
        predictions[s.path] = predict(i,s,future,keys,files,weights,floor)
        h = predictions[s.path][1]
        return any(b<=h and (a,b,c)!=(work,h,q) for a,b,c in prices)

    pending = {-1:''')
s=s.replace('                row = pending.setdefault(j,[])','''                if discard(j,fresh):
                    predictions.pop(fresh.path,None)
                    counters['discard'] += 1
                    continue
                row = pending.setdefault(j,[])''').replace('    support.cache_clear()','    support.cache_clear()\n    lower.cache_clear()').replace('for s in pending.pop(i):','for s in pending.pop(i,[]):')
(p/'triples.py').write_text(s)
s=(p/'pilot-panel.py').read_text().replace('rows,stats=triples(ps,m,w)','''from deadlines import compile_caps
from charges import prune
nodes,roots,_=compile_caps(ps,m,w,[(a,b) for a,b,n in p['frontier']])
def sample(r):
    path=[]
    while r>1:
        (u,v),r=nodes[r][1][0]
        path.append(v)
    return tuple(reversed(path))
seeds=[sample(r) for r in roots]+[prune(m)[1][1][1:]]
rows,stats=triples(ps,m,w,incumbents=seeds)''')
(p/'panel.py').write_text(s)
