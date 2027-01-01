from graph574 import *
from resource_blocks import components
def solution(name,hashcode):
    p=Path(__file__).parent.parent/name
    assert sha256(p.read_bytes()).hexdigest()==hashcode
    return [(v,{abs(i):i>0 for i in sig}) for v,n,sig in (json.loads(t[5:]) for t in p.read_text().splitlines() if t.startswith('json '))]
def endpoints():
    p,R,info,rules,C,alarms,J=info573()
    A=solution('contract572/both.log','df018198a6b499ff29b3616a541ee0672cb8950bd70d4043ae68197510bd0a80')
    (v,y),=solution('retention573/dual.log','2182b21e346cc331f50653453b54dbefb4218829c9f9d3e54aa0db0eb91c11bf')
    u,x=min(A,key=lambda z:sum(z[1][i]!=y[i] for i in y))
    return p,C,J,x,y,u,v

def cost(p,x):
    return sum(b*(p.a.total-v if t else v) for (*_,b,v),t in zip(p.chunks,labels(p.chunks,x)))

def subcube(p,C,J,x,y):
    V={i for i in x if x[i]!=y[i]}
    assert all(satisfies(c,a) for a in (x,y) for c in C)
    f={i if x[i] else -i for i in x if i not in V}|{TRUE}
    R=[tuple(i for i in c if -i not in f) for c in C if f.isdisjoint(c)]
    assert all(len(c)>=2 for c in R)
    F=[(tuple(i for i in (r,g) if i not in f),) for _,_,r,g,b,v in p.chunks if 2*v!=p.a.total and -r not in f and -g not in f]
    G,B=components(V,R,F)
    Z={j:set(map(abs,p.chunks[j][2:4]))&V for j in J}
    return V,R,G,B,Z

def main():
    p,C,J,x,y,u,v=endpoints()
    assert cost(p,x)==u and cost(p,y)==v
    F=p.chunks
    V,R,G,B,Z=subcube(p,C,J,x,y)
    w=Work()
    width=min_fill(G,w)[1]
    print('difference',len(V),len(R),len(B),max(width),sum(1<<h for h in width))
    print('active',[(j,len(U)) for j,U in Z.items() if U])
    total=0
    for Q in sorted(B,key=len,reverse=True):
        a=x|{i:y[i] for i in Q}
        assert all(satisfies(c,a) for c in C)
        delta=cost(p,a)-u
        assert delta>=0
        total+=delta
        print('block',len(Q),delta/p.a.total,[j for j,U in Z.items() if U&Q])
    assert total==v-u
    T=[soft(*F[j][2:4],True) for j in J]
    forced,rows=simplify_units(C,w)
    def changed(items):
        L,_=simplify_units(C+[c for i in items for c in T[i]],w)
        return {abs(t) for t in L if x[abs(t)]!=(t>0)}
    U=[changed([i]) for i in range(len(T))]
    allm=changed(range(len(T)))
    print('units',len(allm),len(set.union(*U)),len(allm-set.union(*U)),len(V-allm),len(allm-V),dict(w))
    for j,S in zip(J,U):
        if S:print('cause',j,len(S),len(V-S))
    print('free',sorted(V-allm)[:40])
if __name__=='__main__':main()
