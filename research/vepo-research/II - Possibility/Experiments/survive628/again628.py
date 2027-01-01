from run628 import *
from preference_cores import simplify_units
def choose(Q,Y,w):
    cnt=Counter(abs(t) for r in Q for t in r)
    def score(k):
        vals=[]
        for t in [k,-k]:
            F,R=simplify_units([(t,),*Q],w) or (set(cnt),[])
            vals.append(sum(cnt[abs(i)] for i in F))
        return min(vals),sum(vals),k
    pivot=max(map(score,sorted(Y)))
    print("pivot",pivot,dict(w))
    return pivot[-1]
def solve(Q,Y,depth,path=()):
    F,R=simplify_units(Q,Work()) or (None,None)
    if F is None:return 0
    Y=Y-set(map(abs,F))
    if depth:
        i=11496 if not path else 10512 if len(path)==1 else 11140 if path[-1]<0 else 10907 if path[0]>0 else 11868
        if i not in Y:return solve(R,Y,0,path)
        a,b=[solve([(t,),*R],Y,depth-1,path+(t,)) for t in (i,-i)]
        return a+b if a!=None and b!=None else None
    v=Work()
    Z={abs(t) for r in R for t in r}|Y
    M={j-offset:(j,TRUE) for j in sorted(Y)}
    gc.collect()
    print("branch",path,len(R),len(Z),len(M))
    try:
        val=fiber(Z,list(R),M,True,v,reverse=True)
        print("val",path,val,log2(val))
        return val
    except OverflowError as exc:print("limit",path,str(exc))
    finally:print('work',dict(v))
def scoped(depth,exact=True,limit=40):
    V,C,D=inputs628('ground')
    w=Work()
    Q,A=project(V,C,D,w,exact,limit)
    print("start",exact,dict(w))
    val=solve(Q,{offset+j for j in D},depth)
    print("total",exact,val,log2(val) if val else None)
if __name__=="__main__":scoped(3)
