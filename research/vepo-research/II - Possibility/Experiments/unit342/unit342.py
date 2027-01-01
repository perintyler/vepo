from cuts340 import *
def problem(V,C,U,hints,w):
    n=max(V)
    def delta(x):return 2*n+x
    def val(i,side):return i if not side or abs(i)not in U else i+(n if i>0 else -n)
    rows=set()
    def add(row):
        r=frozenset(row)
        if not any(-i in r for i in r):
            rows.add(tuple(sorted(r)))
    for c in C:
        add(c);add(val(i,True)for i in c)
    for i in U:
        x,y,d=i,i+n,delta(i)
        for a,b in [(x,y),(-x,-y)]:add([a,b,-d]);add([a,-b,d])
    fresh=3*n
    incidence=defaultdict(set)
    for j,c in enumerate(C):
        for v in c:incidence[abs(v)].add(j)
    for T in [{v}for v in sorted(U)]+list(map(set,hints)):
        assert T and T<=U
        for side in [True,False]:
            options=[]
            for j in sorted(set.union(*(incidence[i]for i in T))):
                c=C[j]
                if not any(abs(x)in U-T for x in c):continue
                fresh+=1
                options.append(fresh)
                for x in c:add([-fresh,-val(x,(abs(x)in T)==side)])
                for inside in (True,False):
                    q=[x for x in c if abs(x)in U and (abs(x)in T)==inside]
                    add([-fresh]+[delta(abs(x))for x in q])
                    add([-fresh]+[val(x,side!=inside)for x in q])
            for x in T:add([-delta(x)]+options)
    w.charge('encoded',sum(map(len,rows)),1000000)
    return n,sorted(rows)
def propagate(rows,start,w):
    d=defaultdict(int,start)
    bad=0
    while True:
        changed=False
        w.charge('passes',1,500)
        for c in rows:
            w.charge('read',len(c))
            allfalse=-1;one=0
            for x in c:
                y=d[-x]
                one=(one&y)|allfalse
                allfalse&=y
            bad|=allfalse
            if not one&~bad:continue
            pre=[-1]
            for x in c:pre.append(pre[-1]&d[-x])
            post=-1
            for i in range(len(c)-1,-1,-1):
                x=c[i]
                z=(pre[i]&post)&~bad
                if z&~d[x]:
                    changed=True;d[x]|=z
                    bad|=d[x]&d[-x]
                post&=d[-x]
        if not changed:break
    return d,bad
def seeds(n,U):
    return {k:1<<v for v in U for k in (-v,n+v,2*n+v)}
def evidence():
    _,_,_,V,C,L=data()
    U=max(regions(V,C,Work()),key=len)
    hints=json.loads((Path(__file__).parent/'cuts.log').read_text().splitlines()[-1])
    assert all(files(t,L)<=8 for t in hints)
    return V,C,L,U,hints
if __name__=='__main__':
    V,C,L,U,hints=evidence()
    for h in [[],hints]:
        w=Work()
        n,rows=problem(V,C,U,h,w)
        d,bad=propagate(rows,seeds(n,U),w)
        possible={v for v in U if not bad>>v&1}
        hist=Counter(files([u for u in U if not d[-(2*n+u)]>>v&1],L)for v in possible)
        print(len(h),len(rows),len(possible),files(possible,L),hist,w,flush=True)
