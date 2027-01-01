from fracture934 import *
from itertools import product
E=Path(__file__).parent

def parity(choices,n):
    delta=set()
    for j in choices:delta.symmetric_difference_update({(j-1)%n+1})
    return tuple(sorted(delta))

def project(rows,n,budget,w):
    result=set()
    for row in rows:
        k=row['cost']
        if k is None or k>budget:continue
        if k<budget:return None
        keys=[sorted({i for i,c in p if i is not None}) for p in row['proofs']]
        for choices in product(*keys):
            w.charge('products',1,4096)
            assert len(set(choices))==len(choices)==budget
            result.add(parity(choices,n))
    return result

def lifts(a,b,F,obs,delta,w):
    w.charge('lifts',1,32)
    X,Y=[F|signed(obs,labels(z,obs)) for z in [a,b]]
    joint=X|{toggled(c,delta) for c in Y}
    try:
        _,free,fixed,_=closure(joint,set(a),w)
    except Infeasible as e:return dict(no=str(e))
    if free:return dict(unknown=len(free))
    x={i:i in fixed for i in a}
    y=toggle(x,delta)
    assert all(i in fixed or -i in fixed for i in x)
    assert valid(x,X) and valid(y,Y)
    return x,y

def study(a,b,F,obs,r):
    V=set(a)
    w=r['work']=Budget()
    w.charge('live',128)
    hard,soft,n=encode(a,b,F,set(),obs,False,w)
    opposed={i for i in V if a[i]!=b[i]}
    assert len(opposed)==586
    s=System(hard,soft,w)
    groups,=partitions(a,b,F,31,w)
    candidates=None
    r['groups']=groups
    r['pairs']=[]
    for P,Q in combinations(groups,2):
        if len(P)+len(Q)<=31:continue
        p,q=P[0],Q[0]
        rows=[split(s,t*lit(p,a),-t*lit(q,a)) for t in [1,-1]]
        here=project(rows,n,3,w)
        r['pairs'].append(dict(pair=[p,q],rows=rows,allowed=None if here is None else sorted(here)))
        if here is not None:
            candidates=here if candidates is None else candidates&here
    if candidates is None:
        r['unknown']='weak cores'
        return
    r['checks']=[]
    for extra in sorted(candidates):
        check=dict(extra=extra)
        r['checks'].append(check)
        if len(extra)!=3:
            check['unknown']='detour'
            continue
        assert not opposed&set(extra)
        both=lifts(a,b,F,obs,opposed|set(extra),w)
        if isinstance(both,dict):check.update(both)
        else:
            x,y=both
            check.update(left=sorted(i for i in V if a[i]!=x[i]),right=sorted(i for i in V if b[i]!=y[i]))
            clusters=lifetime(x,y,F,w)[0]
            check['blocks']=sorted([sorted(block) for block in clusters.values() if len(block)>31])
            check['floor']=max(map(len,clusters.values()))
    r['refuted']=all('no' in g or g.get('floor',0)>31 for g in r['checks'])

def control():
    assert parity([11,21,13],10)==(3,)
    legal={0,1,2,7}
    # 000 and 111 force pairs to separate at capacity one.
    # Add one singleton for each bit. No pair can reach 111.
    legal.add(4)
    for p,q in combinations([1,2,4],2):
        assert any(v&p and not v&q for v in legal)
    assert all((v^7).bit_count()>1 for v in legal-{7})

if __name__=='__main__':
    control()
    for q,a,b,F,obs,B in panels():
        if q['key']!=16:continue
        r=dict(both=q['both'])
        try:study(a,b,F,obs,r)
        except OverflowError as e:r['error']=str(e)
        print(json.dumps(r,sort_keys=True),flush=True)
