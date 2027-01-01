import sys
from pathlib import Path
from collections import Counter
from itertools import combinations, permutations
sys.path.insert(0, str(Path('research/delta-algebra').resolve()))
from git_replay import git, TIP, changes, snapshot
from guards import Guard, Leaf, compose, move, put, prefixes, apply
from test_guards import stepwise, atom

def fixtures():
    f,g = Leaf(0o100644,b'1'), Leaf(0o100755,b'1')
    p,q=b'p',b'q'
    common=[(p,Guard.ABSENT,f),(p,g,f)]
    assert [stepwise(t,common) for t in ({},{p:f})]==[(1,'guard'),(0,'guard')]
    x,y=[(p,f,q)],[(p,Guard.PRESENT,q),(q,f,f)]
    assert atom(x[0])==compose(*map(atom,y))
    assert [stepwise({p:g},w) for w in (x,y)]==[(0,'guard'),(1,'guard')]
    print('typed fixtures passed')

def limited():
    checked=0
    for n in range(1,5):
        P=list(permutations(range(n)))
        for d in range(1,n+1):
            sets=[frozenset(s) for k in range(d+1) for s in combinations(range(n),k)]
            rows={p:tuple(next((j for j in p if j in s),None) for s in sets) for p in P}
            for k in range(1,n+1):
                for family in combinations(P,k):
                    out=list(zip(*(rows[p] for p in family)))
                    good=len(set(out))==len(sets)
                    visible=all(s<=set(t) for s,t in zip(sets,out) if len(s)==d)
                    assert good==visible
                    checked+=1
    print('permutation families', checked)

def replay():
    commits=git('rev-list','--first-parent','--reverse',TIP).decode().splitlines()
    counts=Counter()
    tree={}
    for parent,head in zip([None]+commits,commits):
        edits=changes(parent,head)
        paths={p for p,_,_ in edits}
        if any(a in paths for p in paths for a in prefixes(p)):
            counts['abstain']+=1
            tree=snapshot(head)
            continue
        n=len(edits)
        def probe(order, key):
            counts[key+' calls']+=1
            for i in order:
                counts[key+' visits']+=1
                p,old,_=edits[i]
                if apply(single[i],current) is None:
                    return i
            return None
        single=[atom((p,old or Guard.ABSENT,new)) for p,old,new in edits]
        cases=[()]+[(i,) for i in range(n)]+[(i,i+1) for i in range(n-1)]
        for bad in cases:
            counts[len(bad)]+=1
            current=tree.copy()
            for i in bad:
                p,old,_=edits[i]
                current[p]=Leaf(0o100755 if old and old.mode==0o100644 else 0o100644,
                                old.oid if old else b'synthetic')
            isolates={i for i in range(n) if probe([i],'single') is not None}
            assert isolates==set(bad)
            first=probe(range(n),'fixed')
            last=probe(reversed(range(n)),'fixed')
            assert {first,last}-{None}==isolates
            adaptive=probe(range(n),'adaptive')
            second=None
            if adaptive is not None and adaptive+1<n:
                second=probe(range(adaptive+1,n),'adaptive')
            assert {adaptive,second}-{None}==isolates
            assert first==(bad[0] if bad else None)
            if len(bad)==2:
                counts['masked']+=1
        tree=snapshot(head)
    print(dict(counts))

fixtures()
limited()
replay()
