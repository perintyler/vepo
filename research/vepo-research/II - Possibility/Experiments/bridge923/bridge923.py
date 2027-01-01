from logic914 import Models,Budget,defaultdict,Counter,labels,valid
from route_components import closure,lifetime
from route_saturation import SaturatedRoute
from image_front import signed
from repair_rules import toggle
from pathlib import Path
import json,sys
E=Path(__file__).parent
def cases():
    def saved(f):return {r['key']:r for r in map(json.loads,(E.parent/f).read_text().splitlines())}
    refs=saved('buffer881/data.log')
    fixes=saved('cooccur915/main.log')
    solutions=saved('routes920/main.log')
    for key in [64,48,32,24,80,8,16]:
        z,r=refs[key],solutions[key]
        rows=set(map(tuple,z['F']+fixes[key]['new']))
        V=set(z['V'])
        a,b=[{i:i in ids for i in V} for ids in [r['start'],r['end']]]
        obs={j:tuple(ts) for j,(_,ts,n) in enumerate(z['K'])}
        yield key,a,b,rows,obs,r

def prove(a,b,F,obs,r,out):
    w=out['proof']=Budget()
    w.charge('live',128)
    V=set(a)
    main={i for i in V if a[i]!=b[i]}
    pins=[closure(F|signed(obs,labels(x,obs)),V,w)[2] for x in [a,b]]
    assert main=={abs(t) for t in pins[0] if -t in pins[1]}
    rep=closure(F,V,w)[3]
    clusters=defaultdict(set)
    for i,t in rep.items():clusters[abs(t)].add(i)
    root=max(sorted(main),key=lambda i:len(clusters[abs(rep[i])]))
    group=clusters[abs(rep[root])]
    assert group<=main and len(group)==r['lower']
    geodesic=lifetime(a,b,F,w)[0]
    block=max(geodesic.values(),key=len)
    assert len(block)==r['peak']
    out.update(lower=len(group),peak=len(block),block=sorted(block))
    if len(group)==len(block):return
    pivot=max(sorted(block),key=lambda i:len(clusters[abs(rep[i])]))
    out['pivot']=pivot
    ties=clusters[abs(rep[pivot])].copy()
    M=Models(V,F,[a,b],w)
    split=[]
    for i in sorted(set(block)-ties):
        for t in [1,-1]:
            need={pivot*t,i*t*(1 if a[pivot]!=a[i] else -1)}
            y=M.find(need)
            if y is not None:
                split.append([i,t,sorted(j for j in y if y[j])])
                break
        else:ties.add(i)
    out.update(tied=sorted(ties),splits=split)
    lb=out['semantic']=max(len(group),len(ties))
    if lb==len(block):return
    work=out['screen']=Budget()
    # If none of the residual moving clauses change, the entire old class stays tied.
    relevant=set()
    for row in F:
        if sum(abs(t) in main for t in row)>=2:relevant.update(map(abs,row))
    candidates=[]
    for j,g in sorted(clusters.items()):
        if g&main or len(g)>=len(block) or not g&relevant:continue
        s,e=toggle(a,g),toggle(b,g)
        work.charge('valid',2*sum(map(len,F)))
        if not valid(s,F) or not valid(e,F):continue
        work['direct']+=1
        # Every moving pair already tied under any subset of hard constraints stays tied.
        reduced=set()
        for c in F:
            if any(abs(t) not in main and s[abs(t)]==(t>0) for t in c):continue
            row=tuple(t for t in c if abs(t) in main)
            assert len(row)>=2
            reduced.add(row)
        d=closure(reduced,main,work)[3]
        lower=max(lb,len(g),max(Counter(map(abs,d.values())).values()))
        if lower<len(block):candidates.append((lower,len(g),sorted(g)))
    out['candidates']=sorted(candidates)
    for lower,_,ids in sorted(candidates)[:16]:
        g=set(ids)
        s,e=toggle(a,g),toggle(b,g)
        v=Budget()
        attempt=dict(ids=ids,lower=lower,work=v)
        out.setdefault('attempts',[]).append(attempt)
        try:
            route=SaturatedRoute(s,e,F,lower,v)
            steps,_=route.expand(e,v)
            path=[ids]+steps+[ids]
            x=a
            for step in path:
                x=toggle(x,step)
                assert valid(x,F)
            assert x==b and max(map(len,path))==lower
            out.update(solution=path,width=lower)
            break
        except OverflowError as exc:
            attempt['error']=str(exc)
            if 'memory' in str(exc):break

def test():
    ok={0,2,12,14,3,11,9,13}
    path=[0,2,3,11,9,13,12,14]
    assert all(x in ok for x in path)
    assert all((a^b).bit_count()==1 for a,b in zip(path,path[1:]))
    assert 1 not in ok and 15 not in ok
if __name__=='__main__':
    test()
    for k,a,b,F,obs,r in cases():
        out={'key':k}
        try:prove(a,b,F,obs,r,out)
        except OverflowError as exc:out.update(error=str(exc))
        print(json.dumps(out,sort_keys=True),flush=True)
        if 'memory' in out.get('error',''):break
