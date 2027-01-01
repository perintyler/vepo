"""Differential checks for fixed-length layered paths and ordered discoveries."""
from itertools import product
from collections import Counter

if not __debug__:
    raise SystemExit("assertions required")


def oracle(word,seed):
    if not word:
        return ()
    out=[]
    state=seed
    for j in range(6):
        i=(j+state*state)%len(word)
        pred=str((state+j)%2)
        answer=word[i]==pred
        out.append((i,pred,answer))
        if j>=2 and state%4==0:
            break
        state=(3*state+int(answer)+j)%13
    return tuple(out)


def spell(menus,path):
    return ''.join(m[t] for m,t in zip(menus,path,strict=True))


def optimize(menus,n,notes):
    q=len(notes)
    # One table entry per position and possible byte, shared by all edges.
    first=[dict.fromkeys('01',q) for _ in range(n)]
    for j in reversed(range(q)):
        i,p,b=notes[j]
        for a in '01':
            if (a==p)!=b:
                first[i][a]=j
    arcs=[]
    for i,menu in enumerate(menus):
        for a in range(n+1):
            for tag,w in enumerate(menu):
                if a+len(w)<=n:
                    score=min((first[a+k][c] for k,c in enumerate(w)),default=q)
                    arcs.append(((i,a),tag,score,(i+1,a+len(w))))
    end=len(menus),n
    left={(0,0):(q,())}
    right={end:(q,())}
    for u,t,w,v in arcs:
        if u in left:
            r,path=left[u]
            left[v]=max(left.get(v,(-1,())),(min(r,w),path+(t,)))
    for u,t,w,v in reversed(arcs):
        if v in right:
            r,path=right[v]
            right[u]=max(right.get(u,(-1,())),(min(r,w),(t,)+path))
    choices={}
    for u,t,w,v in arcs:
        if w<q and u in left and v in right and min(left[u][0],right[v][0])>=w:
            choices[w]=left[u][1]+(t,)+right[v][1]
    return (None if end not in left else left[end][1]),choices

def gap(a,b):
    return next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),len(a))


def audit(menus,n,seed):
    all_paths=product(*(range(len(f)) for f in menus))
    expected={p:oracle(spell(menus,p),seed) for p in all_paths if len(spell(menus,p))==n}
    start,_=optimize(menus,n,())
    assert (start is None)==(not expected)
    if start is None:
        counts['infeasible']+=1
        return
    counts['feasible']+=1
    pool=set(expected.values())
    pending=[(0,start)]
    seen=set()
    while pending:
        l,x=pending.pop()
        a=oracle(spell(menus,x),seed)
        counts['queries']+=1
        assert x in expected and a not in seen
        seen.add(a)
        _,children=optimize(menus,n,a)
        assert set(children)=={gap(a,b) for b in pool if a!=b}
        for r,y in children.items():
            assert y in expected and gap(a,expected[y])==r
            if r>=l:
                pending.append((r+1,y))
                counts['branches']+=1
        cells=Counter(b for b in seen)
        for length,y in pending:
            cells.update(b for b in pool if gap(expected[y],b)>=length)
        assert cells==Counter(pool)
    assert seen==pool
    counts['paths']+=len(expected)


menus=(('','1'),('','0'),('','00'),('0','1'),('1','1'),('01','10'))
counts=Counter()
for m in range(4):
    for seq in product(menus,repeat=m):
        for n in range(2*m+1):
            for seed in (1,3,5):
                audit(seq,n,seed)
print(counts)

# Positionwise availability cannot combine incompatible paths.
words={u+v for u,v in product(('','1'),('','0')) if len(u+v)==1}
assert words=={'0','1'} and '10' not in words
# Missing global state: only 00 and 11 satisfy the extra equality constraint.
# Read second bit then first, relative to 00. Relaxed paths include 10.
tests=((1,'0',True),(0,'0',True))
_,relaxed=optimize((('0','1'),('0','1')),2,tests)
assert spell((('0','1'),('0','1')),relaxed[1])=='10'
assert 1 not in {gap('00',s[::-1]) for s in ('00','11')}
# One sibling per depth cannot handle ternary answers.
assert gap('0','1')==gap('0','2')==0 and '1'[:1]!='2'[:1]
# Two different leaves within a single sibling must be explored recursively.
assert gap('0','10')==gap('0','11')==0 and gap('10','11')==1
print("negative controls passed")

linked=('00','11')
assert all(any(s[i]==b for s in linked) for i,b in enumerate('10'))
assert '10' not in linked
# Omitting a tested position from all edge annotations loses its disagreement.
assert gap('0','1')==0 and min([],default=1)==1
