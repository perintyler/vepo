from bool493 import *

class Solver(Diagram):
    def __init__(self,L):
        super().__init__(L)
        self.signs={0:(0,0),1:(0,0)}
        self.imp={}
        self.cache={}
    def implies(self,a,b):
        if a==b or a==0 or b==1:return True
        if a==1 or b==0:return False
        if (a,b) not in self.imp:
            self.L.charge('records',1,400000)
            k,u,v=self.rows[a]
            j,p,q=self.rows[b]
            if j<k:u=v=a
            if k<j:p=q=b
            self.imp[a,b]=self.implies(u,p) and self.implies(v,q)
        return self.imp[a,b]
    def influence(self,q):
        if q not in self.signs:
            k,a,b=self.rows[q]
            u,v=self.influence(a)
            p,r=self.influence(b)
            self.signs[q]=(u|p|(0 if self.implies(b,a) else k),v|r|(0 if self.implies(a,b) else k))
        return self.signs[q]
    def fix(self,C,m,x):
        memo={0:0,1:1}
        def rec(q):
            if q not in memo:
                self.L.charge('restrict',1)
                k,a,b=self.rows[q]
                if not reduce(or_,self.influence(q))&m:v=q
                elif k&m:v=rec(b if x&k else a)
                else:v=self.node(k,rec(a),rec(b))
                memo[q]=v
            return memo[q]
        H=Counter()
        for q,w in C.items():H[rec(q)]+=w
        H.pop(0,None)
        return H
    def groups(self,C):
        adj=Counter()
        for q in C:
            s=reduce(or_,self.influence(q))
            self.L.charge('scopes',s.bit_count())
            for k in bits(s):adj[k]|=s
        key={}
        for k in adj:
            if k in key:continue
            p=k
            while p:
                b=p&-p
                p^=b
                if b not in key:
                    key[b]=k
                    p|=adj[b]
        G=defaultdict(Counter)
        for q,w in C.items():G[key[self.rows[q][0]]][q]=w
        return list(G.values())
    def choose(self,C):
        inc,dec,force=Counter(),Counter(),Counter()
        for q,w in C.items():
            a,b=self.influence(q)
            self.L.charge('influences',a.bit_count()+b.bit_count())
            for k in bits(a):inc[k]+=w
            for k in bits(b):dec[k]+=w
            if (a|b).bit_count()==1:force[a|b]+=w if a else -w
        preferred=seen=0
        active=sorted(inc.keys()|dec.keys())
        for k in active:
            if dec[k]<=max(force[k],0):seen|=k
            elif inc[k]<=max(-force[k],0):
                seen|=k
                preferred|=k
        if seen:return seen,preferred,0
        def score(k):return abs(force[k])*3+max(inc[k],dec[k])
        branch=max(active,key=score)
        return 0,0,branch
    def value(self,C,x):
        self.L.charge('eval',len(C))
        return sum(w*self.truth(q,x) for q,w in C.items())
    def cancel(self,C):
        scope=reduce(or_,(reduce(or_,self.influence(q)) for q in C),0)
        fixed=ones=0
        for k in bits(scope):
            lo=self.fix(C,k,0)
            hi=self.fix(C,k,k)
            hi.subtract(lo)
            c=hi.pop(1,0)
            if c+sum(w for w in hi.values() if w<0)>=0:fixed|=k
            elif c+sum(w for w in hi.values() if w>0)<=0:
                fixed|=k
                ones|=k
        return fixed,ones
    def search(self,C,depth=0,detail=False):
        if depth==0:return self.inner(C,depth,detail)
        H=C.copy()
        val=H.pop(1,0)
        key=tuple(sorted(H.items()))
        if key not in self.cache:
            cost,y=self.inner(H,depth,detail)
            if len(H)<=100 and self.L['cache']+len(H)+1<=150000:
                self.L.charge('cache',len(H)+1)
                self.cache[key]=(cost,y)
        else:
            cost,y=self.cache[key]
            self.L.charge("hits",1)
        return val+cost,y
    def inner(self,C,depth,detail):
        self.L.charge("nodes",1,200000)
        C=C.copy()
        total=C.pop(1,0)
        chosen=0
        while C:
            fixed,ones,k=self.choose(C)
            if not fixed and depth==0:fixed,ones=self.cancel(C)
            if detail and depth==0:print('reduce',len(C),total,fixed.bit_count(),ones.bit_count(),k.bit_length(),self.L['records'],flush=True)
            if not fixed:break
            self.L.charge("fixes",fixed.bit_count())
            chosen|=ones
            C=self.fix(C,fixed,ones)
            total+=C.pop(1,0)
        if not C:return total,chosen
        groups=self.groups(C)
        if len(groups)>1:
            for g in groups:
                w,x=self.search(g,depth+1)
                total+=w
                chosen|=x
            return total,chosen
        best=self.value(C,0)
        mask=0
        for on in (0,k):
            H=self.fix(C,k,on)
            if H[1]>=best:continue
            w,x=self.search(H,depth+1)
            if w<best:best,mask=w,x|on
        return total+best,chosen|mask

def main():
    W,A,L=Work(),Work(),Work()
    P=scores(sys.argv[1],W,A)
    origin=611001561649754259943607527477834775100791199
    d=Solver(L)
    try:
        C=d.fees(convert(P,origin,L))
        print('diagram',len(d.rows),len(C),C[1],dict(L),flush=True)
        z,x=d.search(C,detail=True)
        assert z==d.value(C,x)
        v=measure(convert(P,x^origin,L),L)
        assert v[0]==z
        print('optimum',v,x^origin)
    except OverflowError as e:print("cap",str(e))
    finally:print(dict(L))
if __name__=='__main__':main()
