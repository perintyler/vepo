from bridge923 import *
from nearest_reduce import Infeasible
from repair_rules import toggled
from itertools import combinations
E=Path(__file__).parent

def lit(i,x):return i if x[i] else -i
def gate(F,B,a):
    return F|{toggled(c,B) for c in F}|{(lit(i,a),) for i in B}

def floor(B,start,end,fixed):
    after={-t if abs(t) in B else t for t in fixed}
    missed={abs(t) for t in start if -t in end}-set(map(abs,fixed))
    left={abs(t) for t in start if -t in fixed}
    right={abs(t) for t in end if -t in after}
    return len(left)+len(B)+len(right)+len(missed),sorted(left&right)

def test():
    x=[{i:bool(u>>(i-1)&1) for i in (1,2,3)} for u in range(8)]
    d=Counter()
    w=Budget()
    for family in range(256):
        good={u for u in range(8) if family>>u&1}
        F={tuple(-lit(i,x[u]) for i in x[u]) for u in set(range(8))-good}
        for bit in [1,2,3]:
            for v in good:
                if x[v][bit]:continue
                G=gate(F,{bit},x[v])
                gates={j for j in good if valid(x[j],G)}
                assert gates=={j for j in good if not x[j][bit] and j^(1<<(bit-1)) in good}
                if not gates:continue
                fixed={t for t in [-3,-2,-1,1,2,3] if all(lit(abs(t),x[j])==t for j in gates)}
                dist={v:0}
                todo=[v]
                for u in todo:
                    for r in good-dist.keys():
                        if (u^r).bit_count()==1:
                            dist[r]=dist[u]+1
                            todo.append(r)
                for h in good:
                    if not x[h][bit]:continue
                    lo,_=floor({bit},{lit(i,x[v]) for i in x[v]},{lit(i,x[h]) for i in x[h]},fixed)
                    if h in dist:
                        assert (v^h).bit_count()<=lo<=dist[h]
                        d['checked']+=1
                        if lo>(v^h).bit_count():d['stronger']+=1
                    else:d['no_path']+=1
    return d

def investigate(k,a,b,F,obs,r,prior,both):
    out=dict(key=k,both=both,gates=[])
    V=set(a)
    w=out['work']=Budget()
    w.charge('live',128)
    pins=[closure(F|signed(obs,labels(x,obs)),V,w)[2] for x in [a,b]]
    opposed={abs(t) for t in pins[0] if -t in pins[1]}
    assert opposed=={i for i in V if a[i]!=b[i]}
    rep=closure(F,V,w)[3]
    groups=defaultdict(set)
    for i in opposed:groups[abs(rep[i])].add(i)
    cap=out['cap']=max(map(len,groups.values()))
    assert cap==r['lower']
    out['distance']=len(opposed)
    blocks=sorted(tuple(sorted(s)) for s in groups.values() if len(s)==cap)
    assert len(blocks)<=4
    for ids in blocks:
        B=set(ids)
        record=dict(ids=ids,work=Budget())
        out['gates'].append(record)
        q=record['work']
        q.charge('live',128)
        G=gate(F,B,a)
        try:
            fixed=closure(G,V,q)[2]
        except Infeasible as e:
            record['impossible']=str(e)
            assert prior is None
            continue
        record['floor'],record['twice']=floor(B,*pins,fixed)
        record['canonical'],record['twice_fixed']=floor(B,*[{lit(i,x) for i in V} for x in (a,b)],fixed)
        record['fixed']=len(fixed)
        assert len(opposed)<=record['floor']<=record['canonical']
        y=Models(V,G,[a,b],q).find(set())
        if y is None:record['no_model']=True
        else:
            assert valid(y,F) and valid(toggle(y,B),F)
            record['witness']=sorted(i for i in y if y[i])
        if prior:
            assert y is not None
            x=a
            for batch in prior['steps']:
                if B&set(batch) and x[ids[0]]==a[ids[0]]:
                    assert set(batch)==B and valid(x,G)
                    record['prior']=prior['total']
                x=toggle(x,batch)
            assert x==b and record['canonical']<=record['prior']
    return out

def run():
    print(json.dumps(test(),sort_keys=True),flush=True)
    known={r['key']:r for r in map(json.loads,(E.parent/'split924/main.log').read_text().splitlines()) if 'key' in r}
    for key,a,b,F,obs,r in cases():
        if key not in (80,8,16):continue
        prior=known[key] if 'steps' in known[key] else None
        print(json.dumps(investigate(key,a,b,F,obs,r,prior,False),sort_keys=True),flush=True)
    from peel926 import src
    z,F=src('both')
    r=json.loads((E.parent/'cross927/main.log').read_text())
    obs={j:tuple(ts) for j,(_,ts,n) in enumerate(z['K'])}
    a,b=[{i:i in ids for i in z['V']} for ids in [r['start'],r['end']]]
    print(json.dumps(investigate(16,a,b,F,obs,r,None,True),sort_keys=True))
if __name__=='__main__':run()
