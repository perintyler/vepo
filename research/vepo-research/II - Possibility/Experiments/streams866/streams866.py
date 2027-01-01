from donors837 import cases,json,Path,Budget
from repair_rules import labels,valid,toggle,TRUE
from collections import defaultdict
from itertools import groupby
E=Path(__file__).parent
def route():
    proof={r['key']:r for r in map(json.loads,(E.parent/'increment865/main.log').read_text().splitlines()) if r['tag']=='provider'}
    old={r['key']:r['physical'] for r in map(json.loads,(E.parent/'runs850/main.log').read_text().splitlines()) if r['tag']=='provider'}
    for key,g in groupby(cases(),lambda r:r[0]):
        (_,_,args),(_,_,new)=g
        x,B,H,D,K=args
        A,C=[{i:i in ids for i in x} for ids in old[key]['bits'][:2]]
        obs={j:q for j,(p,q,v) in enumerate(K)}
        assert labels(A,obs)==labels(x,obs) and labels(C,obs)==labels(new[0],obs)
        assert valid(A,B) and valid(C,B)
        yield key,A,C,H,K,proof[key]

def layouts(x,K,w):
    w.charge('terms',sum(len(q)+1 for p,q,v in K))
    active=labels(x,{j:q for j,(p,q,v) in enumerate(K)})
    files=defaultdict(list)
    for j in sorted(active):files[K[j][0]].append(j)
    assert len(files)<2000000
    return {p:tuple(v) for p,v in files.items()},active

def models(A,C,H,K,r,w):
    assert sum(map(len,r['path']))==sum(A[i]!=C[i] for i in A)
    assert max(map(len,r['path']))==r['cap']
    x=A
    for i in range(len(r['path'])+1):
        if i:x=toggle(x,r['path'][i-1])
        w.charge('verify',sum(len(c)+1 for c in H))
        assert valid(x,H)
        files,active=layouts(x,K,w)
        if i==r['split']:
            assert sorted(active)==r['active']
            assert sorted(j for j in A if A[j]!=x[j])==r['selected']
            assert sum(x[j]!=A[j] for j in A)==r['target']
        yield x,files
    assert x==C

def measure(states,K,w):
    seen=set()
    raw=once=writes=silent=files=peak=0
    prev=None
    for x,cur in states:
        for p,v in cur.items():
            w.charge('paths',1,2000000)
            b=sum(K[j][2] for j in v)
            raw+=b;files+=1
            if (p,v) not in seen:
                w.charge('layout',len(v),2000000)
                seen.add((p,v));once+=b
        if prev is not None:
            n=sum(prev.get(p)!=cur.get(p) for p in prev.keys()|cur.keys())
            writes+=n;silent+=int(n==0)
            peak=max(peak,n)
        prev=cur
    return dict(layouts=len(seen),raw=raw,once=once,files=files,silent=silent,writes=writes,peak=peak)

if __name__=='__main__':
    for key,A,C,H,K,r in route():
        w=Budget()
        z=measure(models(A,C,H,K,r,w),K,w)
        print(json.dumps(dict(z,key=key,work=w,steps=len(r['path'])),sort_keys=True))
