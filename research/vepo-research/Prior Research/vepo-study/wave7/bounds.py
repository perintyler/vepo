"""Post-hoc minimum checks to exhibit a hit or exhaust both endpoints."""
from policies import *
def bound(edges,probes):
    hits={v for v,p in probes.items()if p['status']=='hit'}
    forced=set()
    choices=[]
    for pair in edges:
        candidates=hits.intersection(pair)
        if len(candidates)==2:choices.append(sorted(candidates))
        else:forced.update(candidates or pair)
    choices=[e for e in choices if not forced.intersection(e)]
    free=sorted(set(itertools.chain(*choices)))
    for k in range(len(free)+1):
        for add in itertools.combinations(free,k):
            if all(set(e).intersection(add)for e in choices):
                return dict(forced=sorted(forced),extra=list(add),minimum=len(forced)+k)
def calculate():
    answer={}
    for c in modules:
        p=load(base/(c+'.probes.json'))
        edges=[r['vs']for r in load(base/(c+'.json'))['pairs']if r['status']=='hit']
        answer[c]=bound(edges,p['probes'])
        for r in p['results'].values():assert len(r['trace'])>=answer[c]['minimum']
    return answer
if __name__=='__main__':
    out=calculate()
    write(base/'bounds.json',out)
    print([(k,r['minimum'],len(r['forced']))for k,r in out.items()])
