from cores933 import *
from itertools import product
from route_packets import compact
E=Path(__file__).parent

def route(a,b,F,obs,x,z,y,cap,d,r):
    assert labels(x,obs)==labels(a,obs) and labels(y,obs)==labels(b,obs)
    assert all(valid(v,F) for v in [x,y,z])
    assert sum((x[i]!=z[i])+(z[i]!=y[i]) for i in x)==d
    r.update(start=sorted(i for i in x if x[i]),end=sorted(i for i in y if y[i]))
    for trial in ([y],[z,y]):
        u=x
        steps=[]
        work=Budget()
        work.charge('live',128)
        entry=dict(via=len(trial)==2,work=work)
        r.setdefault('routes',[]).append(entry)
        try:
            for v in trial:
                if u==v:continue
                if max(map(len,lifetime(u,v,F,work)[0].values()))>cap:
                    raise OverflowError('tied block')
                obj=SaturatedRoute(u,v,F,cap,work)
                raw,j=obj.expand(v,work)
                packed,split,info=compact(obj,v,raw,j,work)
                assert split==len(packed)
                steps.extend(packed)
                u=v
        except OverflowError as exc:
            if 'memory' in str(exc):raise
            entry['unknown']=str(exc)
            continue
        assert sum(map(len,steps))==d and max(map(len,steps))==cap
        u=x
        for batch in steps:
            u=toggle(u,batch)
            work.charge('validate',len(x)+sum(map(len,F)))
            assert valid(u,F)
        assert u==y
        r['steps']=steps
        return True
    return False

def trycase(a,b,F,obs,q,panel,out):
    d=q['distance']
    cap=q['cap']
    budget=1 if q['key']==8 else 3
    d+=budget
    out.update(cap=cap,distance=d,trials=[])
    w=out['work']=Budget()
    w.charge('live',128)
    if q['key']==8:
        start=toggle(a,[646])
        out['toggle']=valid(start,F) and labels(start,obs)==labels(a,obs)
        if out['toggle']:
            sample=out['prior']={}
            if route(a,b,F,obs,start,start,b,cap,d,sample):
                out['success']='prior'
                return
    hard,soft,n=encode(a,b,F,set(),obs,False,w)
    common=System(hard,soft,w)
    seeds=[a,b]
    V=set(a)
    allvars=set().union(*({i+offset for i in V} for offset in [0,n,2*n]))
    selected=[x for x in panel['witnesses'] if x['cost']==budget]
    if q['key']==16:selected=[x for x in selected if abs(x['u'])==panel['groups'][0][1][0] and abs(x['t'])==panel['groups'][0][0][0]]
    assert selected
    for row in selected:
        pins={(row['t'],),(row['u'],)}
        cores=[sorted({j for j,c in p if j is not None}) for p in row['proofs']]
        assert len(set().union(*cores))==sum(map(len,cores))
        for choice in product(*cores):
            w.charge('choices',1,4096)
            item=dict(pins=sorted(pins),choice=choice)
            out['trials'].append(item)
            for c in sorted(pins):
                common.units.append(len(common.table))
                common.table.append((None,c))
            proof=common.refute(set(choice))
            del common.units[-2:]
            del common.table[-2:]
            if proof:
                item['conflict']=proof
                continue
            if w['attempt']>=24:
                item['skip']=True
                continue
            w.charge('attempt',1,24)
            extra=set()
            for j,eq in soft.items():
                if j not in choice:extra.update(eq)
                else:
                    i=j%n or n
                    extra.update({(i,j),(-i,-j)})
            xids={j-n for j in choice if j<=2*n}
            yids={j-2*n for j in choice if j>2*n}
            def join(x,z,y):return z|{i+n:x[i] for i in a}|{i+2*n:y[i] for i in a}
            hints=[]
            for z in seeds:
                hints.append(join(toggle(a,yids),toggle(z,yids),toggle(b,xids)))
                hints.append(join(toggle(a,xids),z,toggle(b,yids)))
            trial=item['model']=Budget()
            try:
                witness=Models(allvars,hard|extra|pins,hints,trial).find(set())
            except OverflowError as exc:
                if 'memory' in str(exc):raise
                item['unknown']=str(exc)
                continue
            if witness is None:
                item['no']=True
                continue
            z,x,y=[{i:witness[i+m] for i in V} for m in [0,n,2*n]]
            item['split']=sorted(i for i in z if z[i])
            if route(a,b,F,obs,x,z,y,cap,d,item):
                out['success']=len(out['trials'])-1
                return
    out['refuted']=all('no' in t or 'conflict' in t for t in out['trials'])

if __name__=='__main__':
    data=list(map(json.loads,(E.parent/'fracture934/main.log').read_text().splitlines()))[1:]
    for q,a,b,F,obs,B in panels():
        if q['key']==80:continue
        panel,=[s for s in data if s['key']==q['key'] and not s['canonical'] and s['both']==q['both']]
        out=dict(key=q['key'],both=q['both'])
        try:trycase(a,b,F,obs,q,panel,out)
        except OverflowError as exc:out['error']=str(exc)
        print(json.dumps(out,sort_keys=True),flush=True)
