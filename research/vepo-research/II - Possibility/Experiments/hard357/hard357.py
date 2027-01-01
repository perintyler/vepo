from scope356 import cases
from derive348 import discover
from inspect350 import locate,files
from verify349 import verify,Work
from splice341 import Solver,hybrid,encode,cuts
def check(V,C,rep,X,Y):
    S,T=[{i for i in rep if rep[i]in state}for state in [X,Y]]
    k,r=verify(V,C,S,T)
    print('bound',k,len(r),len(S^T),sorted({V[i-1]for i in r}))
    print("models",*(hex(sum(1<<v for v in state))for state in [S,T]),flush=True)
    if len(S^T)<=16:
        D=sorted(S^T)
        valid=0
        relevant=[c for c in C if any(abs(x)in D for x in c)]
        assert 2**len(D)*len(relevant)<=40000000
        for bits in range(2**len(D)):
            s=S^{x for i,x in enumerate(D)if bits>>i&1}
            if all(any((abs(x)in s)==(x>0)for x in c)for c in relevant):valid+=1
        print('valid',valid,2**len(D))
    return k
def solve(V,C,rep,R,L,U,F,k):
    w=Work()
    with Solver()as s:
        s.add(encode(set(L),R,L,U,k))
        seen=set(F)
        for t in sorted(F,key=sorted):s.add('\n'.join(hybrid(R,t,U,w)))
        for j in range(24):
            status=s.check()
            print('test',j,status,s.used,s.size,len(seen),flush=True)
            if status!='sat':break
            X,Y=s.values(set(L),U)
            if check(V,C,rep,X,Y)>=k:return
            batch=set(cuts(X,Y,R,w))-seen
            if not batch:break
            for t in sorted(batch,key=sorted):
                s.add('\n'.join(hybrid(R,t,U,w)))
                seen.add(t)
if __name__=='__main__':
    for key,V,C,rep,R,L,n,gain,loss in cases():
        if key=='file' or key in ('global','omit')and len(V)==2182:continue
        lower=max(map(len,L.values()))
        print('case',len(V),key,lower,flush=True)
        if key=='package':
            for k in range(lower,lower+4):
                w=Work()
                try:tests=discover(L,R,w,k)
                except (ValueError,OverflowError)as e:
                    print('unknown',k,str(e),w['read'],flush=True)
                    continue
                print('upper',k,len(tests),w['read'],flush=True)
                break
        else:
            k=5 if key=='filter' else 7
            parts=locate(R,L,k-1)
            if parts:
                U,F=max(parts,key=lambda p:files(p[0],L))
                print('chosen',len(U),files(U,L),len(F),flush=True)
                solve(V,C,rep,R,L,U,F,k)
