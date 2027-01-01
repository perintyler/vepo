from low576 import *
def cores():
    path=Path(__file__).parent/'main.log'
    assert sha256(path.read_bytes()).hexdigest()=='b721f0f0b9029942ed1e54bd1eeafdd7118e35b48b917e3d8faa8b7786e3c732'
    return [(frozenset(B),tuple(P)) for B,P in json.loads(path.read_text().split('json ')[1])]
def investigate(p,C,J,x,y,u,v,U):
    Q=cores()
    T,W,base=price(p)
    w=Work()
    V,R,G,B,Z=subcube(p,C,J,x,y)
    big=max(B,key=len)
    H,tab=U[0]
    common={j for j in J if not Z[j]}
    locked=V-big
    def check(D,z,paid):
        A=C+[(i if x[i] else -i,) for i in sorted(locked)]+[c for j in sorted(D|common) for c in soft(*p.chunks[j][2:4],True) if c!=(TRUE,)]
        if simplify_units(A+[c for i,t in enumerate(T) if i not in paid for c in t],w) is None:return
        F,I=extensions(set(x),A,T,paid,w)
        if not I[0]:return
        a=F|address(I,0,w)
        assert all(satisfies(c,a) for c in A)
        assert cost(p,a)==base+z
        return sum(1<<i for i in x if x[i]!=a[i])
    failures=[]
    direct=Counter()
    extras=set()
    used={}
    for D,(d,m) in sorted(tab.items(),key=lambda t:(-len(t[0]),sorted(t[0]))):
        z,k,paid=hit([P for b,P in Q if b<=D],W,w)
        assert base+z<=u+d
        if base+z==u+d:
            direct['exact']+=1
            continue
        if any(D<=B and z==j for B,j in used):
            direct['reused']+=1
            continue
        l=check(D,z,paid)
        if l is None and k==2:
            W2=[v*(1+len(W))+int(i in paid) for i,v in enumerate(W)]
            _,_,alt=hit([P for b,P in Q if b<=D],W2,w)
            l=check(D,z,alt)
        if l is None:
            failures.append(sorted(D))
            continue
        used[D,z]=l
        delta={i for i in x if l>>i&1 and i not in V}
        print('improved',sorted(D),(u+d-base-z)/p.a.total,sorted(delta)[:20])
        extras|=delta
        direct['lifted']+=1
    print('counts',direct,len(failures),failures[:6],sorted(extras),dict(w))
    print('json',json.dumps([(sorted(D),z,l) for (D,z),l in used.items()]))
if __name__=='__main__':
    args=endpoints()
    investigate(*args,upper(*args))
