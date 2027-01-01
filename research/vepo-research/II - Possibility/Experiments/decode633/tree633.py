from table633 import *
class Code:
    def __init__(self):
        self.nodes=[(),()]
        self.index={}
    def gate(self,t,l,h):
        if l==h:return l
        key=t,l,h
        if key not in self.index:
            if len(self.nodes)>=150000:raise OverflowError("program")
            self.index[key]=len(self.nodes)
            self.nodes.append(key)
        return self.index[key]
    def eval(self,u,X):
        work=0
        while u>=2:
            b,l,h=self.nodes[u]
            u=h if b&X else l
            work+=1
        return u,work
def adaptive(code,K,A,B,w):
    U=A|B
    size=1<<len(K)
    allbits=(1<<size)-1
    col={b:allbits//((1<<(1<<j))+1)<<(1<<j) for j,b in enumerate(K)}
    failed={}
    win={}
    def possible(S,budget):
        if not S&B:return 0,0
        if not S&A:return 0,1
        if not budget or failed.get(S,0)>=budget:return None
        if S in win and win[S][0]<=budget:return win[S]
        w.charge('branch',len(K))
        options=[]
        a,b=S&A,S&B
        r,s=a.bit_count(),b.bit_count()
        for t in K[1:]:
            c=col[t]
            x,y=(a&c).bit_count(),(b&c).bit_count()
            if 0<x+y<r+s:
                options.append((max(x*y,(r-x)*(s-y)),t))
        for _,t in sorted(options):
            c=col[t]
            low=possible(S&~c,budget-1)
            if low==None:continue
            high=possible(S&c,budget-1)
            if high==None:continue
            if S not in win:
                w.charge("memo",1,200000)
                w.charge("words",(S.bit_length()+63)//64,2000000)
            win[S]=1+max(low[0],high[0]),code.gate(t,low[1],high[1])
            return win[S]
        if S not in failed:
            w.charge("memo",1,200000)
            w.charge("words",(S.bit_length()+63)//64,2000000)
        failed[S]=budget
        return None
    t=K[0]
    for d in range(len(K)):
        low=possible(U&~col[t],d)
        if low==None:continue
        high=possible(U&col[t],d)
        if high!=None:return d,code.gate(t,low[1],high[1])
    raise AssertionError
def compile_all(T):
    code=Code()
    depths={}
    roots={}
    totals=Counter()
    peak=Counter()
    for i,(K,A,B) in T.items():
        w=Work()
        try:depths[i],roots[i]=adaptive(code,K,A,B,w)
        except OverflowError as exc:
            print("limit",exc,len(K),i,dict(w))
            continue
        totals.update(w)
        peak|=w
    print("tree",Counter(depths.values()),sum(depths.values()),len(code.nodes),dict(totals),dict(peak))
    return code,roots,depths
if __name__=="__main__":
    *_,diag,seed,O=instance()
    T=tables(diag,seed,O,Work())
    code,roots,depths=compile_all(T)
