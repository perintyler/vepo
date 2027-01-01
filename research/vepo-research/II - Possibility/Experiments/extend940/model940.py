from lifts935 import *
E=Path(__file__).parent
def distance(a,b):return sum(a[i]!=b[i] for i in a)

def pricing(a,b,D):
    n=max(a)
    base=0
    soft={}
    for i in a:
        if a[i]!=b[i]:
            base+=1
            if i in D:
                soft[i+n]=soft[i+2*n]=[(lit(i,a),)]
        else:
            v=-i if i in D else i
            base+=int(i in D)
            soft[i+n]=[(-i,i+n),(i,-i-n)]
            soft[i+2*n]=[(-v,i+2*n),(v,-i-2*n)]
    return base,soft
def join(x,z,y):
    n=max(x)
    return z|{i+n:x[i] for i in x}|{i+2*n:y[i] for i in y}

def controls():
    states=[{1:bool(i&1),2:bool(i&2)} for i in range(4)]
    count=0
    for a,b,x,y,z,h in product(states,repeat=6):
        if any(a[i]!=b[i] and (a[i]!=x[i] or b[i]!=y[i]) for i in a):continue
        D={i for i in a if z[i]!=h[i]}
        base,soft=pricing(a,b,D)
        value=base+sum(not valid(join(x,z,y),eq) for eq in soft.values())
        assert value==distance(x,z)+len(D)+distance(h,y)
        count+=1
    return count

def path(a,b,F,obs,x,z,D,y,r):
    h=toggle(z,D)
    assert all(valid(v,F) for v in [x,z,h,y])
    assert labels(x,obs)==labels(a,obs) and labels(y,obs)==labels(b,obs)
    r.update(start=sorted(i for i in x if x[i]),pre=sorted(i for i in z if z[i]),end=sorted(i for i in y if y[i]),
             crossing=sorted(D),length=distance(x,z)+len(D)+distance(h,y))
    w=r['work']=Budget()
    w.charge('live',128)
    try:
        steps=[]
        for idx,(u,v) in enumerate([(x,z),(h,y)]):
            if idx:
                steps.append(sorted(D))
            if u==v:continue
            floor=max(map(len,lifetime(u,v,F,w)[0].values()))
            r.setdefault('floors',[]).append(floor)
            if floor>46:raise OverflowError('large tied class')
            obj=SaturatedRoute(u,v,F,46,w)
            raw,j=obj.expand(v,w)
            packed,k,_=compact(obj,v,raw,j,w)
            assert k==len(packed)
            steps.extend(packed)
        assert sum(map(len,steps))==r['length'] and max(map(len,steps))==46
        u=x
        for row in steps:
            w.charge('verify2',len(a)+sum(map(len,F)))
            u=toggle(u,row)
            assert valid(u,F)
        assert u==y
        r['steps']=steps
    except OverflowError as e:
        if 'memory' in str(e):raise
        r['error']=str(e)

def main():
    old=json.loads((E.parent/'span939/main.log').read_text().splitlines()[-1])
    q,a,b,F,obs,_=next(z for z in panels() if z[0]['both'])
    B=set(old['ids'])
    z={i:i in old['pre'] for i in a}
    report=dict(controls=controls(),baseline={},cases=[])
    path(a,b,F,obs,a,z,set(old['delta']),b,report['baseline'])
    print(json.dumps(report['baseline'],sort_keys=True),flush=True)
    w=report['work']=Budget()
    w.charge('live',128)
    base,_,n=encode(a,b,F,set(),obs,False,w)
    base|={(lit(i,a),) for i in B}
    for extra in product(*old['rounds'][-1]['packed']):
        D=B|set(extra)
        assert len(D)==46
        hard=base|{toggled(c,D) for c in F}
        constant,soft=pricing(a,b,D)
        s=System(hard,soft,w)
        r=dict(extra=extra,constant=constant,proofs=[],cores=[],tries=[])
        report['cases'].append(r)
        used=set()
        while True:
            p=s.refute(used)
            if not p:break
            core=sorted({j for j,c in p if j is not None})
            r['proofs'].append(p)
            if not core:
                r['impossible']=True
                break
            r['cores'].append(core)
            used.update(core)
        if r.get('impossible'):continue
        r['floor']=constant+len(r['cores'])
        for picks in product(*r['cores']):
            w.charge('products',1,4096)
            row=dict(picks=picks)
            r['tries'].append(row)
            proof=s.refute(set(picks))
            if proof:
                row['conflict']=proof
                continue
            if w['trial']>=15:
                row['unknown']='trials'
                break
            w.charge('trial',1,15)
            rows=hard|{c for j in soft if j not in picks for c in soft[j]}
            guesses=[]
            for v in [z,a,b]:
                guesses.append(join(a,v,b))
            m=row['solver']=Budget()
            m.charge('live',128)
            try:y=Models(set(guesses[0]),rows,guesses,m).find(set())
            except OverflowError as e:
                if 'memory' in str(e):raise
                row['unknown']=str(e)
                continue
            if y is None:
                row['impossible']=True
                continue
            v,x,t=[{i:y[i+j] for i in a} for j in [0,n,2*n]]
            path(a,b,F,obs,x,v,D,t,row)
            assert row['length']==r['floor']
            if 'steps' in row:break
    del report['baseline']
    print(json.dumps(report,sort_keys=True),flush=True)
if __name__=='__main__':main()
