from bias551 import *
from bisect import bisect_right

def envelope(lines):
    # Each line has intercept, slope and a mismatch mask.
    best={}
    for a,b,z,m in lines:
        if b not in best or a<best[b][0]:best[b]=(a,z,m)
        elif a==best[b][0]:
            _,y,n=best[b]
            best[b]=(a,min(y,z),m|n|(y^z))
    starts=[]
    pieces=[]
    for b in sorted(best,reverse=True):
        a,z,m=best[b]
        while pieces:
            c,d,y,_=pieces[-1]
            t=Fraction(a-c,d-b)
            if t>starts[-1]:break
            starts.pop()
            pieces.pop()
        starts.append(t if pieces else Fraction(0))
        pieces.append((a,b,z,m))
    return starts,pieces

def bits(m):
    while m:
        bit=m&-m
        yield bit.bit_length()-1
        m-=bit

def merge(pieces,w):
    events=defaultdict(list)
    for starts,lines in pieces:
        prev=(0,0,0,0)
        for t,(a,b,z,m) in zip(starts,lines):
            events[t].append((a-prev[0],b-prev[1],z^prev[2],m^prev[3]))
            prev=a,b,z,m
            w.charge('merge_lines',1)
    A=B=Z=M=0
    starts=[]
    lines=[]
    for t,diffs in sorted(events.items()):
        for a,b,z,m in diffs:A+=a;B+=b;Z^=z;M^=m
        starts.append(t)
        lines.append((A,B,Z,M))
    return starts,lines

def engine(cost,w,now):
    @cache
    def solve(V,Q):
        w.charge('states',1,400000)
        starts,lines=compute(V,Q)
        if starts:
            i=bisect_right(starts,now[0])-1
            starts=[Fraction(0)]+starts[i+1:]
            lines=lines[i:]
        w.charge('pieces',len(lines),400000)
        return starts,lines
    def compute(V,Q):
        if Q and Q[0][0]==0:return [],[]
        if not V:return [Fraction(0)],[(0,0,0,0)]
        if V.bit_count()==1 and not Q:
            a,b=cost[V.bit_length()-1]
            return envelope([(0,0,0,0),(a,b,V,0)])
        # Mismatches only forbidden when set, with nonnegative future
        # cost, can be permanently cleared. Propagate unit rows first.
        positives=forced_one=forced_zero=0
        for s,m in Q:
            positives|=s^m
            if s.bit_count()==1:
                forced_one|=s^m
                forced_zero|=m
        forced_zero|=(V&now[1])&~positives
        if forced_zero&forced_one:return [],[]
        clear=forced_zero|forced_one
        if clear:
            H=tuple(sorted({(s&~clear,m&~clear) for s,m in Q if not (s&forced_one^m&clear)}))
            starts,lines=solve(V&~clear,H)
            if not forced_one:return starts,lines
            A=sum(cost[i][0] for i in bits(forced_one))
            B=sum(cost[i][1] for i in bits(forced_one))
            return starts,[(u+A,v+B,z|forced_one,m) for u,v,z,m in lines]
        used=0
        frequency=Counter()
        for s,m in Q:
            w.charge('degree',s.bit_count())
            used|=s
            frequency.update(bits(s))
        if V!=used:
            rest=solve(used,Q)
            if not rest[0]:return [],[]
            return merge([rest]+[solve(1<<i,()) for i in bits(V^used)],w)
        groups=[]
        remain=V
        while remain:
            U=remain&-remain
            last=0
            while U!=last:
                w.charge('connections',len(Q))
                last=U
                for s,m in Q:
                    if s&U:U|=s
            remain^=U
            groups.append(U)
        if len(groups)>1:
            sets=[solve(U,tuple((s,m) for s,m in Q if s&U)) for U in groups]
            if any(not d for d,r in sets):return [],[]
            return merge(sets,w)
        k=min(frequency,key=lambda i:(-frequency[i],i))
        h=1<<k
        a,b=cost[k]
        choices=[]
        for z in [0,h]:
            R=tuple(sorted({(s&~h,m&~h) for s,m in Q if not (s&h) or m&h==z}))
            _,lines=solve(V^h,R)
            w.charge('options',len(lines))
            choices.extend((u+a,v+b,y|h,m) if z else (u,v,y,m) for u,v,y,m in lines)
        return envelope(choices)
    return solve

def quick(C,T,E,idx,units,w):
    todo=[]
    fixed=set()
    def inspect(c):
        w.charge('shrink',len(c))
        if not fixed.isdisjoint(c):return True
        left=0
        for i in c:
            if -i not in fixed:
                if left:return True
                left=i
        if not left:return False
        todo.append(left)
        return True
    pending=defaultdict(list)
    todo.append(TRUE)
    todo.extend(units)
    for j in E:
        for c in T[j]:
            if len(c)==1:todo.append(c[0])
            else:
                for i in c:pending[-i].append(c)
    for i in todo:
        if i in fixed:continue
        if -i in fixed:return True
        fixed.add(i)
        for c in idx.get(i,()):
            if not inspect(c):return True
        for c in pending.get(i,()):
            if not inspect(c):return True
    return False

def validate(C,F,target,z,w,idx,units):
    T=[soft(r,g,target[j]^bool(z>>j&1)) for j,(_,_,r,g,b,v) in enumerate(F)]
    E=conflict(C,T,range(len(T)),w)
    if E is not None:
        assert E
        for j in sorted(E):
            if j not in E:continue
            if quick(C,T,E-{j},idx,units,w):E=E-{j}
        # Recheck the conflict with all other preferences absent.
        assert simplify_units(C+[c for j in sorted(E) for c in T[j]],w) is None
        return E
    fixed,R=simplify_units(C+[c for t in T for c in t],w)
    x={abs(i):i>0 for i in fixed}
    if R:raise OverflowError('residual')
    return x

def sweep(cost,oracle,w):
    now=[Fraction(0),0]
    solve=engine(cost,w,now)
    blocks={}
    owner={}
    for i,(a,b) in enumerate(cost):
        blocks[i]=({i},[],envelope([(0,0,0,0),(a,b,1<<i,0)]))
        owner[i]=i
    t=Fraction(0)
    curve=[]
    conflicts=[]
    for iteration in range(10000):
        nxt=None
        A=B=Z=M=0
        for V,Q,(starts,lines) in blocks.values():
            w.charge('parts',1)
            k=bisect_right(starts,t)-1
            a,b,z,m=lines[k]
            A+=a
            B+=b
            Z|=z
            M|=m
            if k+1<len(starts) and (nxt is None or starts[k+1]<nxt):nxt=starts[k+1]
        x=oracle(Z)
        if isinstance(x,dict):
            if curve:
                u,c,d,y,_=curve[-1]
                assert t>u and A+B*t==c+d*t and B<=d
                if B==d:
                    if nxt is None:
                        assert B==Z==0
                        return curve,conflicts
                    t=nxt
                    continue
            w.charge('accepted',1,4096)
            curve.append((t,A,B,Z,M))
            if nxt is None:
                assert B==Z==0
                return curve,conflicts
            t=nxt
        else:
            w.charge('learned',1,4096)
            mask=sum(1<<i for i in x)
            forbid=Z&mask
            assert forbid
            conflicts.append((mask,forbid))
            V=set()
            Q=[(mask,forbid)]
            for k in sorted({owner[i] for i in x}):
                vs,qs,_=blocks.pop(k)
                V.update(vs)
                Q.extend(qs)
            key=min(V)
            for i in V:owner[i]=key
            w['max']=max(w['max'],len(V))
            now[0]=t
            now[1]=sum(1<<i for i,(a,b) in enumerate(cost) if a*t.denominator+b*t.numerator>=0)
            if len(V)>45 and (len(V)//50> w['band'] or not w['first']):
                w['first']=1
                w['band']=len(V)//50
                print('block',iteration,len(V),len(Q),len(x),Counter((s.bit_count(),m.bit_count()) for s,m in Q).most_common(4),Counter(j for s,m in Q for j in bits(s)).most_common(4))
            blocks[key]=(V,Q,solve(sum(1<<i for i in V),tuple(sorted(Q))))
    raise OverflowError('rounds')

def real(a,F,C,d,x):
    N=a.total
    target=[presence(d,r,g) for _,_,r,g,b,v in F]
    cost=[(b*(2*v-N if h else N-2*v),b) for (*_,b,v),h in zip(F,target)]
    w=Work()
    base=objective(F,N,d)
    assert all(satisfies(c,d) for c in C)
    idx=defaultdict(list)
    units=[]
    for c in C:
        if len(c)==1:units.append(c[0])
        else:
            for i in c:idx[-i].append(c)
    def oracle(z):
        y=validate(C,F,target,z,w,idx,units)
        if isinstance(y,dict):
            assert y.keys()==x.keys() and all(satisfies(c,y) for c in C)
            assert z==sum(1<<j for j,(_,_,r,g,b,v) in enumerate(F) if target[j]!=presence(y,r,g))
        return y
    try:
        curve,Q=sweep(cost,oracle,w)
        assert curve[0][1]+base==objective(F,N,x)
        assert dist(F,x,d)==curve[0][2]
        print('summary',len(curve),len(Q),float(curve[1][0]/N),float(curve[-1][0]/N))
        reversals=[i for i in range(1,len(curve)) if curve[i][3]&~curve[i-1][3]]
        print('reversals',len(reversals),reversals[:10])
        from pathlib import Path
        old=Path(__file__).parent.parent/'both553'/('pure.log' if d==D[0] else 'new.log')
        L=next(json.loads(s[5:])[0] for s in old.read_text().splitlines() if s.startswith('json '))
        assert [[str(t/N),u+base,b,z] for t,u,b,z,m in curve]==L
        print('ambiguous',[(i,r[4].bit_count()) for i,r in enumerate(curve) if r[4]][:12],sum(bool(r[4]) for r in curve))
        forced={}
        for i in reversals:
            _,_,_,y,h=curve[i-1]
            _,_,_,z,m=curve[i]
            J=z&~y&~h&~m
            if J:forced[i]=list(bits(J))
        print('forced',len(forced),forced)
        if forced:
            i=min(forced)
            for j in forced[i]:print('event',j,F[j][:5],target[j])
            for k in [i-1,i]:
                t,u,b,z,m=curve[k]
                model=oracle(z)
                image=build(a,model)
                print('witness',k,float(t/N),b,fingerprint(image),check(variants(a),PATH,image))
        print('variation_json',json.dumps([m for t,u,b,z,m in curve]))
    finally:print('work',dict(w))
if __name__=='__main__':
    a,F,C,D,X=begin()
    for j in [0,1]:
        print('arm',j)
        real(a,F,C,D[j],X[j])

