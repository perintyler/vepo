"""Enumerate a finite observation tree and solve by backward induction."""
from collections import defaultdict
from functools import cache
from historyresidence_budget_control import empty,step,product,shortest
from historycausal_branch_control import room,eligible,fits


def language(src,f,n,errors=True):
    alphabet=list(product(range(len(f)),[False,True]))
    if errors:
        alphabet.append((None,False))
    traces=set()
    def add(t,states):
        traces.add(t)
        if len(t)<n:
            for x,b in alphabet:
                new=step(src,states,x,b)
                if new:
                    add(t+((None if x is None else f[x],b),),new)
    add((),empty)
    return traces


def tree(ts,d):
    out=defaultdict(set)
    roots=set()
    for t in ts:
        obs=[(t[:i],t[i:i+d]) for i in range(len(t)+1)]
        roots.add(obs[0])
        for a,b in zip(obs,obs[1:]):
            out[a].add(b)
    return roots,out


def game(ts,d,dst):
    roots,out=tree(ts,d)

    @cache
    def win(obs,live):
        for child in out[obs]:
            x,h=child[0][-1]
            options=step(dst,frozenset([live]),x,h)
            if not any(win(child,s) for s in options):
                return False
        return True
    return all(win(r,frozenset()) for r in roots)


def criterion(src,dst,f,n,d):
    m=shortest(src,dst,f)
    return (m is None or n<m) and room(src,dst,f,max(0,n-d))


def run(where,build=False):
    cap=(1,0,(0,0))
    ts=language(cap,(0,1),4)
    assert [game(ts,d,cap) for d in range(5)]==[False,False,True,True,True]
    print(len(ts),"encoded traces, preview two is first feasible")
