from cores933 import *
E=Path(__file__).parent

def partitions(a,b,F,cap,w):
    rep=closure(F,set(a),w)[3]
    old=lifetime(a,b,F,w)[0]
    groups=[]
    for block in old.values():
        if len(block)<=cap:continue
        local=defaultdict(set)
        for i in block:local[abs(rep[i])].add(i)
        parts=sorted([sorted(q) for q in local.values()],key=lambda q:(-len(q),q))
        assert all(len(q)<=cap for q in parts)
        groups.append(parts)
    return groups

def split(S,t,u):
    S.w.charge('pair',1,512)
    S.w.charge('clause',2,2000000)
    for v in [t,u]:
        S.units.append(len(S.table))
        S.table.append((None,(v,)))
    used=set()
    trail=[]
    while True:
        proof=S.refute(used)
        if proof is None:break
        keys={j for j,c in proof if j is not None}
        assert not keys&used
        trail.append(proof)
        if not keys:break
        used.update(keys)
    del S.table[-2:]
    del S.units[-2:]
    return dict(t=t,u=u,proofs=trail,cost=None if trail and not keys else len(trail))

def solve(a,b,F,obs,cap,fix,r):
    w=r['work']=Budget()
    w.charge('live',128)
    groups=r['groups']=partitions(a,b,F,cap,w)
    hard,soft,n=encode(a,b,F,set(),obs,fix,w)
    s=System(hard,soft,w)
    r['n']=n
    r['witnesses']=[]
    bounds=r['bounds']=[]
    for parts in groups:
        p=parts[0][0]
        costs=[]
        for other in parts[1:]:
            j=other[0]
            for sign in [1,-1]:
                x=split(s,sign*lit(p,a),-sign*lit(j,a))
                r['witnesses'].append(x)
                if x['cost'] is not None:costs.append(x['cost'])
        if not costs:
            r['impossible']=True
            return
        bounds.append(min(costs))
    r['lower']=max(bounds,default=0)

def controls():
    # Two pairs share a single escape bit.
    a=dict.fromkeys(range(1,6),False)
    b=toggle(a,[1,2,3,4])
    F={(5,-1,2),(5,-2,1),(5,-3,4),(5,-4,3)}
    r={}
    solve(a,b,F,{},1,True,r)
    assert r['bounds']==[2,2]
    x=a
    for j in (5,1,2,3,4,5):
        x=toggle(x,[j])
        assert valid(x,F)
    assert x==b and r['lower']==2
    print(json.dumps(r,sort_keys=True))
if __name__=='__main__':
    controls()
    for q,a,b,F,obs,B in panels():
        if q['key']==80:continue
        for fix in [True,False]:
            r=dict(key=q['key'],both=q['both'],canonical=fix)
            try:solve(a,b,F,obs,q['cap'],fix,r)
            except OverflowError as e:r['error']=str(e)
            if not q['both'] and 'error' not in r:
                assert r['lower']+q['distance']<=q['gates'][0]['prior']
            print(json.dumps(r,sort_keys=True),flush=True)
