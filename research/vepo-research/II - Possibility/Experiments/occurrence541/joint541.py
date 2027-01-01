from scope541 import *
import gc

def read_terms():
    p=Path(__file__).with_name('scope.log')
    assert sha256(p.read_bytes()).hexdigest()=='f33b2d52df42ba7117e5b8f67a0e4083505bb608d9374d18716b080b18c358e1'
    t,c=p.read_text().splitlines()[-2:]
    return json.loads(t.split(' ',1)[1]),json.loads(c.split(' ',1)[1])

def cell(f,J,B,h,w):
    # Force min(B) and h true. Skipped free coordinates contribute powers of 2.
    assert h in B and h!=min(B)
    pos={}
    m=0
    for v in sorted(B):
        pos[v]=m
        if v not in (min(B),h):m+=1
    @cache
    def visit(q):
        w.charge('cells',1)
        if not q:return 1
        i,l,r=f.nodes[q]
        if i in (min(B),h):return side(r,pos[i])
        return side(l,pos[i]+1)+side(r,pos[i]+1)
    def side(z,start):
        k,q=z
        nxt=pos[f.nodes[q][0]] if q else m
        assert nxt>=start
        return k*visit(q)<<(nxt-start)
    out=side(J,0)
    visit.cache_clear()
    return out

def joints(C,order,index,w,K):
    N,A,f=index
    bags,children=tree(C,order,w)
    rank={i:j for j,i in enumerate(order)}
    queries=defaultdict(list)
    for v in sorted(K):queries[min(map(rank.get,v))].append(v)
    assert N
    f.w=w
    pool={j:[('pre',edge)] for j,(_,edge) in enumerate(A)}
    A.clear()
    f.collect(pool)
    answer={}
    for j in reversed(range(len(order))):
        w['step']=j
        batch=pool.pop(j)
        P=batch[0][1]
        R=batch[1][1] if len(batch)>1 else (N,0)
        assert (len(batch)==1)==(len(bags[j])==1)
        M=f.remove(P,j)
        Z=quotient(f,R,M,w)
        J=f.apply(True,P,Z)
        a,b=totals(f,J,bags[j],w)
        assert a+b==N
        answer[order[j]]=b
        for v in queries[j]:
            k=max(map(rank.get,v))
            answer[v]=cell(f,J,bags[j],k,w)
            assert max(0,b+answer[order[k]]-N)<=answer[v]<=min(b,answer[order[k]])
        for c in children[j]:
            X=J
            for i in sorted(bags[j]-bags[c]):
                X=f.remove(X,i)
            pool[c].append(('separator',X))
        if len(f.nodes)>95000 or len(f.memo)>130000:f.collect(pool)
    return answer

def with_zero(a,b,N,x,y):
    if x>0 and y>0:return 0
    if x>0:return a
    if y>0:return b
    return a+b-N

def main():
    N,M,L=load()
    T,Z=read_terms()
    S=scopes(T)
    Q=S-{tuple(map(abs,c)) for c in Z}
    total=Counter()
    wsum=Counter()
    sums=Counter()
    for j,p,P,R,o in intervals(L):
        gc.collect()
        w,u=Work(),Work()
        fixed={abs(i) for i in P}
        K={v for v in Q if not fixed.intersection(v)}
        I=compile_index(set(o),R,o,w)
        n=I[0]
        z=joints(R,o,I,u,K)
        del I
        for i in P:z[abs(i)]=n if i>0 else 0
        for a,b in Q-K:z[a,b]=min(z[a],z[b])
        total.update(z)
        sums[j]+=n
        wsum.update(forward=w['apply'],reverse=u['apply'],divide=u['divide'],sums=u['sum'],cells=u['cells'])
        print('part',j,p,len(K),n.bit_length(),u['cells'],u['peak'])
    assert all(total[i]==v for i,v in M.items())
    assert [sums[j] for j in range(len(L))]==data()[1]
    for x,y in Z:
        a,b=abs(x),abs(y)
        total[a,b]=with_zero(M[a],M[b],N,x,y)
    assert set(total)==set(M)|S
    print('work',dict(wsum))
    errors=[]
    for i,j in S:
        v=total[i,j]
        assert max(0,M[i]+M[j]-N)<=v<=min(M[i],M[j])
        errors.append((abs(v*N-M[i]*M[j]),i,j))
    print('dependence',sum(e>0 for e,i,j in errors),max(errors)[0]/N**2,max(errors)[1:])
    print('pairs_json',json.dumps([[i,j,total[i,j]] for i,j in sorted(S)]))
if __name__=='__main__':main()
