from collections import Counter,defaultdict
from itertools import permutations,product,pairwise
from word import S,T,Pattern,single,compile_jobs,chains
from line_order import Hunk

a,b,z=(0,0),(0,1),(0,2)
def run(initial,jobs):
    current=list(initial)
    data=initial.copy()
    for job,(h,) in jobs:
        row=[S,*current,T]
        try:
            p=row.index(h.span[0])
        except ValueError:
            return None
        if tuple(row[p:p+len(h.span)])!=h.span:
            return None
        added=[(job,i) for i in range(len(h.payload))]
        data.update(zip(added,h.payload))
        row[p+h.lo:p+h.hi]=added
        current=row[1:-1]
    return tuple((x,data[x]) for x in current)


def check_graph(jobs,plan):
    pos,neg=Counter(),Counter()
    members=defaultdict(set)
    for j,g in jobs:
        s=single(j,g)
        pos.update(s.after)
        neg.update(s.before)
        for x,y in s.before:
            if y[0]<=0:
                members[x].add(y)
    start=set()
    for x in {u for u,v in neg if u[0]<=0}:
        lost=[y for u,y in neg-pos if u==x]
        if lost:
            assert len(lost)==1
            start.add((x,lost[0]))
        else:
            assert len(members[x])==1
            start.add((x,next(iter(members[x]))))
    assert start==plan.before
    assert (Counter(start)+pos)-neg==Counter(plan.after)


def check_plan(plan,initial,expected):
    if plan is None:
        assert expected is None
        return
    result=plan.install(initial)
    assert (None if result is None else tuple(result.items()))==expected
    if result is None:
        return
    before=list(initial)
    row=[S,*before,T]
    for guard,fresh in plan.splices():
        p=row.index(guard[0])
        assert tuple(row[p:p+len(guard)])==guard
        row[p+1:p+len(guard)-1]=fresh
    assert row==[S,*result,T]


def main():
    words=[{v:bytes([v[1]]) for v in row}
           for n in range(4) for row in permutations([a,b,z],n)]
    def ins(x,y): return Hunk((x,y),1,1,(b'n',))
    def drop(x,y,w): return Hunk((x,y,w),1,2)
    fs=[ins(S,T),ins(S,a),ins(a,b),ins(b,T),drop(S,a,b),drop(a,b,T),
        Hunk((a,b),1,1),Hunk((S,a,b,T),1,3,(b'k',)),
        Hunk((S,a,b),1,2,(b'c',))]
    for job in (1,2,3):
        t=job,0
        fs.extend([drop(S,t,T),drop(a,t,b),ins(t,b)])
    stats=Counter()
    cases=set()
    for selection in product(fs,repeat=3):
        orders=[tuple((j+1,(selection[j],)) for j in perm) for perm in permutations(range(3))]
        # Small enough for all permutations and 16 inputs with an operation cap.
        plans=[compile_jobs(o) for o in orders]
        valid={p for p in plans if p is not None}
        assert len(valid)<=1,(selection,plans)
        stats['multisets']+=1
        if valid:
            stats['successful_families']+=1
            stats['multiple_orders']+=sum(p is not None for p in plans)>1
            plan=next(iter(valid))
            check_graph(orders[0],plan)
            cases.add(plan)
        for order,p in zip(orders,plans):
            # Exhaust on every satisfiable order, sample rejects deterministically.
            if p is None and stats['multisets']%4:
                continue
            for initial in words:
                expected=run(initial,order)
                check_plan(p,initial,expected)
                stats['checks']+=1
                stats['successes']+=expected is not None
    print(dict(stats),'distinct patterns',len(cases))
    assert stats['checks']<=300000
if __name__=='__main__':
    main()
