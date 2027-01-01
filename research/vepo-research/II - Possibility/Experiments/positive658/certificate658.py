from requests658 import *
from collections import deque

def explain(rows,pins,w):
    known={TRUE:()}
    trail=deque()
    for t in pins:
        assert -t not in known
        known[t]=()
    pending=deque(rows)
    watch=defaultdict(list)
    while pending or trail:
        if trail:
            t=trail.popleft()
            pending.extend(watch[t])
        if not pending:continue
        r=pending.popleft()
        w.charge("visit",len(r))
        if not known.keys().isdisjoint(r):continue
        live=[t for t in r if -t not in known]
        if not live:
            seen=set()
            nodes=[r]
            while nodes:
                d=nodes.pop()
                if d in seen or not d:continue
                seen.add(d)
                nodes.extend(known[-t] for t in d if -t in known)
            return seen
        if len(live)==1:
            t=live[0]
            known[t]=r
            trail.append(-t)
        else:
            for t in live:
                if r not in watch[t]:watch[t].append(r)

def maximize(weak,Q,w):
    groups=weak.group
    masks={g:1<<i for i,g in enumerate(sorted(set(groups.values())))}
    forbidden=[sum(masks[g] for g in row) for row in weak.edges]
    current=sum({masks[groups[j]] for j in Q})
    checked=defaultdict(list)
    for r in forbidden:
        for b in bits(r):checked[b].append(r)
    for b in masks.values():
        if not b&current:
            w.charge('maximal',len(checked[b]))
            if not any(r&(current|b)==r for r in checked[b]):current|=b
    return weak.witness({j for j,g in groups.items() if masks[g]&current},w)

def search(p,V,B,T,G,D,K,plan):
    w=Work()
    weak,strong,choices,A,C,lost=losses(V,B,T,G,D,w)
    base=weak.clauses
    rows=base+sorted(T)
    assert all(not any(t!=e and t&e==t for t in C) for e in lost)
    cert={}
    for e in lost:
        Q=tuple(sorted(choices[b][0] for b in bits(e)))
        pins=set(t for j in Q for t in D[j])
        proof=explain(rows,pins,w)
        if proof is None:continue
        R=proof&T
        assert R
        x=maximize(weak,Q,w)
        assert valid(x,base) and set(Q)<=labels(x,D)
        failed={r for r in T if not valid(x,[r])}
        w.charge('failure',len(T))
        assert R&failed
        cert[Q]=(R,x,failed)
    conflicts={}
    for q,(R,x,A0) in cert.items():
        others={s for s,(S,y,B0) in cert.items() if s!=q and (A0&S or B0&R)}
        conflicts[q]=None,others
    chosen=sorted(greedy(conflicts,w))
    print('trace',p,len(lost),len(cert),Counter(len(R) for R,x,fail in cert.values()),len(chosen),dict(w))
    distinct={frozenset(R) for R,x,A0 in cert.values()}
    print('patterns',p,len(distinct),len(set().union(*distinct)),len({frozenset(A0&R) for R,x,A0 in cert.values()}))
    v=Work()
    for q in chosen:
        R,x,failed=cert[q]
        assert all(valid(x,cert[s][0]) for s in chosen if s!=q)
        assert refuted(base+sorted(R),[tuple(t for j in q for t in D[j])],v)[0]
        assert not x[1] and not x[2] and labels(x,D)==labels(toggle(x,{2}),D)
        print("proof",json.dumps([p,q,sorted(R),hex(sum(1<<i for i in V if x[i]))]))
    print('checked',p,len(chosen),dict(v))
    return cert
if __name__=='__main__':
    for args in problems():search(*args)
