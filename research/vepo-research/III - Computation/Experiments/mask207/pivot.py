from collections import Counter,defaultdict
from bisect import bisect_left
class Columns:
    def __init__(self,ad,docs):
        self.ad=ad
        self.memo=defaultdict(dict)
        self.cost=C=Counter()
        self.docs=docs
        self.cols=[]
        self.var=[]
        for k,col in enumerate(zip(*(s+b'\0' for s in docs.values()),strict=True)):
            d={}
            for j,b in zip(docs,col,strict=True):
                C['build']+=1
                d[b]=d.get(b,0)|(1<<j)
            C['masks']+=len(d)
            self.cols.append(d)
            if len(d)>1:self.var.append(k)
    def change(self,i,old,live):
        q,p,_,_,r,*_=old
        C=self.cost
        C['checks']+=1
        k=bisect_left(self.var,p)
        same=live
        while k<len(self.var) and self.var[k]<=r:
            j=self.var[k]
            same&=self.cols[j][self.docs[i][j]]
            C['eq']+=1
            k+=1
        return live^same
    def actual(self,old,mask):
        ad=self.ad
        C=self.cost
        orig,p=old[:2]
        kw=orig>=165
        stack=[(orig,p,p,-1,0,mask)]
        while stack:
            q,i,t,m,z,M=stack.pop()
            for ch,d in self.cols[i].items():
                C['intersect']+=1
                V=d&M
                if not V:continue
                C['steps']+=1
                nxt,skip,setmark,val,yes=ad.step(q,ch)
                a,b=(i,val) if setmark else (m,z)
                if nxt<0:
                    yield (orig,p,t,a,i,b if kw else ad.canon[b],int(a!=-1),ch if not kw and a<0 else -1),V
                else:
                    j=i+int(ch!=0)
                    stack.append((nxt+165*kw,j,j if ch and skip else t,a,b,V))
    def answers(self,old,M):
        key=old[:2]
        d=self.memo[key]
        for a,mask in d.items():
            self.cost['cached']+=1
            v=mask&M
            if v:
                M^=v
                yield a,v
                if not M:return
        for a,v in self.actual(old,M):
            if a not in d:self.cost['stored']+=1
            d[a]=d.get(a,0)|v
            yield a,v
    def split(self,i,scans,G,start=0):
        C=self.cost
        live=sum(1<<j for j in G)
        out=defaultdict(int)
        for k in range(start,len(scans)):
            if live==(1<<i):break
            old=scans[k]
            M=self.change(i,old,live)
            if not M:continue
            D=self.memo[old[:2]]
            if old not in D:C["pivot_stored"]+=1
            D[old]=D.get(old,0)|(live^M)
            for actual,V in self.answers(old,M):
                if old!=actual:
                    out[k,actual]|=V
                    live^=V
        assert live&(1<<i)
        out[None]=live
        C['groups']+=len(out)
        return out
