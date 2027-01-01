from verify631 import *
def graph(o,x,program,w):
    d,u=x
    guards,code,start=program
    inv=inverter(d)
    states=[(0,())]
    ids={}
    @cache
    def copy(g):
        if g<2:return g
        i,l,h=guards.nodes[g]
        return d.make(i,copy(l),copy(h))
    @cache
    def visit(p,z):
        if p==1:
            assert z==0
            return 0
        i,l,h=d.nodes[p]
        assert code[z][0]==i
        arcs=[]
        for f,q in enumerate([l,h]):
            if q:
                g,a,b=code[z][1+f]
                G=copy(g)
                for t,nxt,R in [(0,a,inv(G)),(1,b,G)]:
                    s=d.apply(q,R)
                    if s:arcs.append((f,t,visit(s,nxt)))
        key=o[i-1],tuple(arcs)
        if key not in ids:
            w.charge('states',1,200000)
            w.charge('arcs',len(arcs),2000000)
            ids[key]=len(states)
            states.append(key)
        return ids[key]
    try:return states,visit(u,start)
    finally:
        visit.cache_clear()
        copy.cache_clear()
        inv.cache_clear()
def blocked(diag,seen,w,witness=0):
    states,u=diag
    @cache
    def pair(p,q):
        if not p:
            assert not q
            return 0
        w.charge("pairs",1,200000)
        i,P=states[p]
        j,Q=states[q]
        assert i==j
        out=-1
        for a,b,t in P:
            for c,d,h in Q:
                w.charge("cross",1)
                if (seen&i and a!=c) or (p==q and t>h):continue
                R=pair(min(t,h),max(t,h))
                if R!=-1:
                    if out<0:out=0
                    out|=R
                    if a==c and b!=d:out|=i
        return out
    try:
        bad=pair(u,u)
        assert bad>=0
        def walk(p,q,k):
            if p==0:
                assert not k
                return 0,0
            i,P=states[p]
            j,Q=states[q]
            for a,b,t in P:
                for c,d,h in Q:
                    if seen&i and a!=c:continue
                    R=pair(min(t,h),max(t,h))
                    if R<0:continue
                    new=0 if i==k and a==c and b!=d else k
                    if not new or R&new:
                        L,H=walk(t,h,new)
                        return L|i*a,H|i*c
            raise AssertionError
        if witness:return {i:walk(u,u,i) for i in bits(witness)}
        return bad
    finally:pair.cache_clear()

from order632 import findings
def loss(X,y,o,W,i,f,w):
    e,r=y
    @cache
    def price(q):
        if q==1:return 0
        w.charge('price',1)
        j,s,t=e.nodes[q]
        b=o[j-1]
        return min((price(z)+W[b]*(bool(X&b)!=bit) for bit,z in enumerate([s,t]) if z and (b!=i or f==bit)),default=100000)
    try:return price(r)
    finally:price.cache_clear()
def cores(left,right,key,W,o,x,y,program,diag):
    U=union(o)
    work=Work()
    def rep(i):return min(j for j in key if key[j]==i)
    def reduce(M,want=False):
        while M:
            w=Work()
            work.charge('questions',1,400)
            bad=blocked(diag,U^M,w,M if want else 0)
            work.charge('cross',w['cross'])
            if want:return bad
            if not M&~bad:return M
            M&=bad
        return 0
    M=reduce(U)
    for count in range(12):
        if not M:break
        N=M
        for i in list(bits(M)):
            if i&N:
                Z=reduce(N^i)
                if Z:N=Z
        print("core",count,[rep(i) for i in bits(N)])
        minimum=[]
        for i,(a,b) in reduce(N,True).items():
            assert not (a^b)&(~N|i)
            gaps=[]
            for X in (a,b):
                Y,_=evaluate(o,X,program)
                lift(left,key,X,work)
                lift(right,key,Y,work)
                price=sum(W[t] for t in bits(X^Y))
                margin=loss(X,y,o,W,i,not bool(Y&i),work)-price
                assert margin>=0
                gaps.append((int(bool(Y&i)),price,margin))
            assert gaps[0][0]!=gaps[1][0]
            print('witness',rep(i),a,b,gaps)
            minimum.extend(g[-1] for g in gaps)
        print('forced',count,min(minimum),dict(work))
        M=reduce(M^N)
    print("left",M.bit_count())
if __name__=='__main__':cores(*findings())
