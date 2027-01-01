from legal517 import raw,partition
from fixed517 import stable as quotient
from joint_profile import recover
from spelling_files import family,FileDictionary,assemble
from spelling_cost import bits,subsets,Work
from line_edits import read_snapshot
from visit_route import REFS
from collections import Counter,defaultdict
from fractions import Fraction
from operator import or_
from functools import reduce

def domain(w):
    old,new=map(read_snapshot,REFS)
    flags,C=raw(old,new,w)
    rep,R=quotient(set(range(1,len(flags)+1)),C,w)
    cubes=partition(set(rep.values()),R,w)
    paths,pairs,stable,v=recover()
    assert flags==paths
    return pairs,stable,v,rep,[(sum(1<<(j-1) for j in yes),sum(1<<(j-1) for j in free)) for yes,free in cubes]

def setup(pairs,stable,v,rep,cubes,w):
    projection={1<<(i-1):1<<(r-1) for i,r in rep.items()}
    rows=defaultdict(dict)
    newer=defaultdict(dict)
    for s,z in v.items():
        row=Counter()
        for i,c in z.items():row[projection[i] if i else 0]+=c
        rows[len(s)][s]=dict(row)
        if (amount:=sum(z.values())):newer[len(s)][s]=amount
    T,M,menus=family(pairs,stable,newer,w)
    return projection,rows,T,M,menus

def groups(t,m,projection,cubes,w):
    def project(z):return reduce(or_,(projection[i] for i in bits(z)),0)
    tests=[(key,project(a),project(b)) for key,(a,b) in m.logic.items()]
    fixed=t.fixed|sum(k for k,a,b in tests if a&b)
    tests=[(k,a,b) for k,a,b in tests if not a&b]
    out=defaultdict(list)
    for on,free in cubes:
        base=fixed
        residual=[]
        for k,a,b in tests:
            if a&~(on|free) or b&on:base|=k
            elif free&(a|b):residual.append((k,a&free,b&free))
        scope=reduce(or_,(a|b for k,a,b in residual),0)
        w.charge('parts',1<<scope.bit_count(),2000000)
        w.charge('keytests',len(residual)<<scope.bit_count())
        for x in subsets(scope):
            d=base|sum(k for k,a,b in residual if a&~x or b&x)
            out[d].append((on|x,free^scope))
    return out

def moments(cubes,w):
    pop=0
    z=Counter()
    for on,free in cubes:
        assert not on&free
        k=1<<free.bit_count()
        pop+=k
        w.charge('bits',on.bit_count()+free.bit_count())
        for b in bits(on):z[b]+=k
        for b in bits(free):z[b]+=k//2
    z[0]=pop
    return z

def profile(v,z,w):
    w.charge('counts',sum(map(len,v.values())))
    q={s:sum(c*z[i] for i,c in row.items()) for s,row in v.items()}
    assert all(a>=0 for a in q.values())
    return {s:a for s,a in q.items() if a}

def solve(t,d,menu,q,w,u):
    if not d:return [0]*5
    keys={t.words[b.bit_length()-1] for b in bits(d)}
    costs=t.direct(d)
    j=min(menu,key=lambda j:costs[j])
    assert costs[j]==min(costs)
    opt=FileDictionary(t.n,keys,set(),q,w)
    values=opt.direct(opt.old)
    a=min(range(t.n),key=values.__getitem__)
    best=opt.mass+values[a]
    direct=transfer=left=right=0
    for s,count in q.items():
        ok,hops=opt.lookup(opt.old,a,s)
        yes,used=t.lookup(d,j,s)
        assert ok==yes==(s in keys)
        direct+=hops*count
        transfer+=used*count
        for side,order in enumerate((range(t.n),reversed(range(t.n)))):
            rem=opt.old
            paid=0
            for pos in order:
                paid+=1
                rem&=opt.columns[pos].get(s[pos],0)
                if not rem:break
            assert bool(rem)==ok
            if side:right+=count*paid
            else:left+=count*paid
            u.charge('try',paid)
        u.charge('traces',hops+used)
    assert best==direct<=min(transfer,left,right)
    return [best,transfer,left,right,min(left,right)]

def main():
    w,u,a=Work(),Work(),Work()
    data=domain(w)
    projection,rows,T,M,menus=setup(*data,w)
    cubes=data[-1]
    pop=moments(cubes,u)[0]
    assert pop==96018288871424
    totals=[0]*5
    shapes=[]
    for n,t in T.items():
        ds=groups(t,M[n],projection,cubes,u)
        size=0
        extra=0
        for d,c in ds.items():
            z=moments(c,u)
            size+=z[0]
            q=profile(rows[n],z,u)
            costs=solve(t,d,menus[n],q,a,u)
            totals=[x+y for x,y in zip(totals,costs)]
            extra+=costs[1]-costs[0]
        assert size==pop
        shapes.append((len(ds),n))
        if extra:print('loss',n,len(ds),str(Fraction(extra,pop)))
    print('shapes',sum(k for k,n in shapes),sorted(shapes,reverse=True)[:12])
    print('totals',totals,pop)
    print('means',[x/pop for x in totals])
    print('mass',moments(cubes,u).most_common(5))
    print('work',dict(w),dict(u),dict(a))
if __name__=='__main__':main()
