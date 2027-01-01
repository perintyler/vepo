"""Deterministic counting on metadata only. No remote access or code review."""
import json,itertools,collections,math
from pathlib import Path
from functools import lru_cache
d=Path(__file__).resolve().parent
data=json.loads((d/'frames.json').read_text())
f=data['frames']
rv=[{int(p):v for p,v in frame['files'].items()} for frame in f]
targets=data['targets']
events=(d.parent/'2026-12-16-prevent-review-overload/events.tsv').read_text().splitlines()
ready=next(s.split()[0] for s in events if 'ready_for_review' in s)
first=max(i for i,x in enumerate(f) if x['time']<=ready)
N=len(f); scans=range(N)
neighbors=collections.defaultdict(set)
for a,b in data['pairs']+data['refs']:
    neighbors[a].add(b)
    neighbors[b].add(a)
def can(i,j,p,scope):
    if i>j or rv[i].get(p)!=rv[j][p]:return False
    if scope=='anchors':return True
    if scope=='context':return all(rv[i].get(q)==rv[j].get(q) for q in neighbors[p])
    if scope=='whole':return rv[i]==rv[j] and f[i]['base']==f[j]['base']
    raise ValueError(scope)
def windows(scope):
    return [[i for i in range(j+1) if can(i,j,p,scope)] for _,j,p in targets]
def union(xs):
    out=0
    for x in xs:out|=x
    return out
def maximize(win,k,allowed):
    masks={i:sum(1<<j for j,w in enumerate(win) if i in w) for i in allowed}
    return max(((union(masks[i] for i in combo).bit_count(),combo) for combo in itertools.combinations(allowed,k)),
               key=lambda pair:pair[0])
def minimum(win):
    # Exact hitting set, retaining a feasible solution. All findings are eligible at own head.
    masks=[sum(1<<j for j,w in enumerate(win) if i in w) for i in scans]
    @lru_cache(None)
    def solve(live):
        if not live:return ()
        j=min((j for j,w in enumerate(win) if live&(1<<j)),key=lambda j:len(win[j]))
        choices={live&masks[i]:i for i in win[j]}
        options=[mask for mask in choices if not any(mask!=x and mask&x==mask for x in choices)]
        return min(((choices[mask],)+solve(live & ~mask) for mask in options),key=len)
    sol=sorted(solve((1<<len(win))-1))
    assert all(set(w)&set(sol) for w in win)
    # Disjoint opportunities certify necessary distinct rounds without trusting the solver.
    occupied=set()
    cert=[]
    for j,w in sorted(enumerate(win),key=lambda pair:max(pair[1])):
        if not occupied.intersection(w):
            cert.append(targets[j][0]);occupied.update(w)
    assert len(cert)==len(sol), "certificate not tight"
    return sol,cert
def oracle(scope):
    w=windows(scope)
    minplan,cert=minimum(w)
    return dict(windows={r[0]:z for r,z in zip(targets,w)},minimum_rounds=len(minplan),plan=minplan,
                distinct_required=len(cert),certificate=cert,
                max_by_rounds={k:maximize(w,k,scans) for k in (1,2,3)},
                expect_ready=maximize(w,3,range(first,N)),
                strictly_earlier=maximize([[x for x in z if x<t[1]] for z,t in zip(w,targets)],3,scans))
oracles={k:oracle(k) for k in ['anchors','context','whole']}
for k,v in oracles.items():print(k,{a:b for a,b in v.items() if a not in ('windows','certificate','plan')})
(d/'oracle.json').write_text(json.dumps(oracles,indent=1)+'\n')
def changes(a,b):
    return {p for p in a.keys()|b.keys() if a.get(p)!=b.get(p)}
def schedule(start,threshold):
    picks=[start]
    for i in range(start+1,N):
        a,b=rv[picks[-1]],rv[i]
        if 100*len(changes(a,b))>=threshold*len(a.keys()|b.keys()):
            picks.append(i)
            if len(picks)==3:break
    return picks
slices={int(k):v for k,v in data['slices'].items()}
tests=set(data['tests'])
stem={p:set(g)-{p} for g in data['stem_groups'] for p in g}
def choose(i,seen,limit,policy):
    now=rv[i]
    # Prefer unreviewed versions, then implementation, then first-seen sort.
    def key(p):
        return ((p,now[p]) in seen,p in tests,p)
    paths=sorted(now,key=key)
    if policy=='full':return paths
    if policy=='new':return [p for p in paths if (p,now[p]) not in seen]
    if policy=='git':return paths[:limit]
    if policy=='git+pair':
        result=[]
        for p in paths:
            if p in result:continue
            result.append(p)
            mates=[q for q in stem.get(p,()) if q in now and (p in tests)!=(q in tests)]
            if len(mates)==1 and mates[0] not in result:result.append(mates[0])
        return result[:limit]
    # Retrospective slice membership, charged once per contained visit. Round robin over slices.
    buckets=collections.defaultdict(list)
    for p in paths:
        for owner in slices.get(p,['other']):
            buckets[owner].append(p)
    result=[]
    for group in itertools.zip_longest(*buckets.values()):
        for p in group:
            if p is None:continue
            if policy in ('graph','graph-dedup'):
                choices=[q for q in neighbors[p] if q in now and set(slices.get(q,()))!=set(slices.get(p,()))]
                if policy=='graph-dedup' and p in result:continue
                result.append(p)
                if choices:
                    mate=min(choices,key=key)
                    if policy=='graph' or mate not in result:result.append(mate)
            else:result.append(p)
    return result[:limit]
def score(indices,policy,limit):
    seen=set()
    picked={}
    visits=0
    prior_delta={}
    changed_at={}
    for i in indices:
        if policy=='stream':
            changed_at.update({k:i for k in changes(prior_delta,rv[i])})
            prior_delta=rv[i]
            candidates=[p for p,v in rv[i].items() if (p,v) not in seen]
            candidates.sort(key=lambda p:(-changed_at[p],p in tests,p))
            picked[i]=candidates[:min(192-visits,64 if i==indices[0] else limit)]
        else:picked[i]=choose(i,seen,limit,policy)
        seen.update((p,rv[i][p]) for p in picked[i])
        visits+=len(picked[i])
    covered=[]
    context=[]
    early=[]
    for ix,(id,j,p) in enumerate(targets):
        hits=[i for i in indices if p in picked[i] and can(i,j,p,'anchors')]
        if hits:covered.append(id)
        if any(i<j for i in hits):early.append(id)
        if any(can(i,j,p,'context') and (neighbors[p]&rv[i].keys())<=set(picked[i]) for i in hits):
            context.append(id)
    return dict(rounds=len(indices),heads=indices,policy=policy,limit=limit,
                visits=visits,duplicates=sum(len(v)-len(set(v)) for v in picked.values()),
                exact=len(covered),prior=len(early),context=len(context),eligible=covered)
check=min(j for _,j,p in targets)
results=[]
for label,start in [('opening',0),('first_check',check),('ready',first)]:
    for threshold in [10,25,50]:
        indices=schedule(start,threshold)
        for policy in ['full','new','git','git+pair','slices','graph','graph-dedup']:
            for limit in ([None] if policy in ('full','new') else [32,64,128]):
                res=score(indices,policy,limit)
                results.append(dict(start=label,threshold=threshold,**res))
                if threshold==25 and limit in [None,64]:
                    print(label,indices,policy, 'visits',res['visits'],'dupes',res['duplicates'],'exact',res['exact'],'earlier',res['prior'],'context',res['context'])
for indices in [list(scans),sorted({j for _,j,_ in targets}),list(oracles['anchors']['max_by_rounds'][3][1])]:
    for policy in ['full','new']:
        r=score(indices,policy,None)
        results.append(dict(start='control',threshold=None,**r))
        print('control',len(indices),policy,r['visits'],r['exact'],r['prior'],r['context'])
for label,start in [('opening',0),('first_check',check),('ready',first)]:
    for per in [2,3,4,6]:
        r=score(list(range(start,N)),'stream',per)
        results.append(dict(start=label,threshold=None,**r))
        print('post-hoc stream',label,per,r['visits'],r['exact'],r['prior'],r['context'])
(d/'policies.json').write_text(json.dumps(results,separators=(',',':'))+'\n')
