from move630 import *
def synth(o,x,y,W,w):
    src,start=x
    d,u=y
    nodes=[(len(o)+1,None,None)]
    span=[0]
    intern={}
    def make(i,L,H):
        if L==H:return L
        k=min(L[0],H[0])
        a,b=L[0]-k,L[1]
        c,f=H[0]-k,H[1]
        key=i,(a,b),(c,f)
        if key not in intern:
            w.charge('nodes',1,149999)
            intern[key]=len(nodes)
            nodes.append(key)
            span.append(max(a+span[b],c+span[f]))
        return (k,intern[key])
    def choose(X,Y):
        (a,x),(b,y)=sorted((X,Y))
        if x==y or a+span[x]<=b:return a,x
        c,t=merge(x,b-a,y)
        return a+c,t
    @cache
    def merge(x,gap,y):
        w.charge('apply',1,400000)
        i,l,h=nodes[x]
        j,s,t=nodes[y]
        if i<j:s=t=(0,y)
        if j<i:l=h=(0,x)
        return make(min(i,j),choose(l,(gap+s[0],s[1])),choose(h,(gap+t[0],t[1])))
    choices=Diagram(len(o))
    policy={}
    @cache
    def less(a,b,gap):
        w.charge('less',1,200000)
        if a==b:return int(gap>0)
        if span[a]<gap:return 1
        if span[b]+gap<=0:return 0
        i,l,h=nodes[a]
        j,s,t=nodes[b]
        if i<j:s=t=(0,b)
        if j<i:l=h=(0,a)
        def step(x,y):return less(x[1],y[1],gap+y[0]-x[0])
        return choices.make(min(i,j),step(l,s),step(h,t))
    @cache
    def visit(p,q):
        if q==1:
            assert p==1
            return (0,0)
        w.charge('cofactor',1,200000)
        i,l,h=d.nodes[q]
        j,s,t=src.nodes[p]
        assert i==j
        def arm(flag,a):
            choices=[]
            for take,z in enumerate([l,h]):
                if z:
                    c,n=visit(a,z)
                    choices.append((c+(W[o[i-1]] if flag!=take else 0),n))
            if len(choices)==1:guard=int(bool(h))
            else:
                (lc,ln),(hc,hn)=choices
                guard=less(hn,ln,lc-hc+(flag^prefer))
            w.charge("rules",1,2000000)
            policy[p,q,flag]=guard
            return choices[0] if len(choices)==1 else choose(*choices)
        if not s:return arm(1,t)
        if not t:return arm(0,s)
        return make(i,arm(0,s),arm(1,t))
    try:return (nodes,visit(start,u)),choices,policy
    finally:
        less.cache_clear()
        merge.cache_clear()
        visit.cache_clear()

def pack(o,x,y,choices,policy,w):
    d,u=x
    e,v=y
    used=set()
    states=[()]
    ids={}
    @cache
    def compile_state(p,q):
        if p==1:
            assert q==1
            return 0
        w.charge("reachable",1,200000)
        i,l,h=d.nodes[p]
        j,s,t=e.nodes[q]
        assert i==j
        def edge(f,a):
            if not a:return None
            b=policy[p,q,f]
            used.add(b)
            assert choices.nodes[b][0]>i
            return b,compile_state(a,s) if b!=1 else None,compile_state(a,t) if b else None
        key=i,edge(0,l),edge(1,h)
        if key not in ids:
            w.charge("strategy",1,200000)
            ids[key]=len(states)
            states.append(key)
        return ids[key]
    try:
        start=compile_state(u,v)
        from caller_diagrams import compact
        guards,mapping=compact(choices,{i:i for i in sorted(used)})
        def translate(row):
            if row!=None:return mapping[row[0]],*row[1:]
        code=[()]+[(i,translate(l),translate(h)) for i,l,h in states[1:]]
        print("pack",len(choices.nodes),len(used),len(guards.nodes),len(code),dict(w))
        return guards,code,start
    finally:compile_state.cache_clear()
def evaluate(o,X,program):
    guards,code,state=program
    Y=0
    visits=0
    for i,b in enumerate(o,1):
        j,l,h=code[state]
        assert i==j
        g,m,n=h if b&X else l
        while g>1:
            k,r,s=guards.nodes[g]
            g=s if X&o[k-1] else r
            visits+=1
        Y|=g*b
        state=n if g else m
    assert state==0
    return Y,visits
def build(o,x,y,W):
    w=Work()
    target,choices,policy=synth(o,x,y,W,w)
    print("synthesis",dict(w))
    return target,pack(o,x,y,choices,policy,Work())

from opt632 import graph,peel,blocked,links,solve
from verify631 import certify
if __name__=="__main__":
    left,right,key,W,A,B=real()
    for prefer in [0,1]:
        o,x,y=both(W,A,B)
        target,program=build(o,x,y,W)
        certify(o,x,y,W,target,program,Work())
        diag=graph(o,x,program,Work())
        U=union(o)
        R=U^union(key[i] for i in [126,596,600,608,634])
        while R:
            S=R&blocked(diag,U^R,Work())
            if S==R:break
            R=S
        rep={b:min(j for j in key if key[j]==b) for b in o}
        print("favor",prefer,R.bit_count(),[rep[t] for t in bits(R)])
        M=peel(diag,U,False)
        L=links(diag,M,Work())
        w=Work()
        try:print("min",prefer,[rep[t] for t in bits(solve(L,w))],dict(w))
        except OverflowError as exc:print('limit',exc,dict(w))
