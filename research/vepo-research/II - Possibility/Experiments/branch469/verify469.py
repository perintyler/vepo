from tree467 import data,Work,Path,bits
from spelling_source import require
import json

def verify(p,w,k,clause,L,yes=0,no=0):
    require(type(p) is list)
    L.charge("nodes",1,200000)
    if p and type(p[0]) is int:
        i,left,right=p
        require(0<=i<len(w))
        b=1<<i
        require(not b&(yes|no))
        verify(left,w,k-w[i],clause,L,yes|b,no)
        verify(right,w,k,clause,L,yes,no|b)
        return
    remaining=list(w)
    for x,y in p:
        L.charge("priced",1,2000000)
        require(type(y) is int and y>0)
        a=clause(x)
        require(not yes&a)
        for b in bits(a&~no):
            remaining[b.bit_length()-1]-=y
        k-=y
    require(min(remaining)>=0 and k<=0)

def audit(t,row,L):
    w=[]
    for col in t.columns:
        slots=0
        for part in col.values():
            if (t.optional|t.fixed)&part:slots+=1<<(t.optional&part).bit_count()
        w.append(slots)
    losses={}
    lower=[0]*100
    for b,k,p in row:
        require(type(b) is int and 0<=b<=99 and type(k) is int and k>0)
        def clause(x):
            require(type(x) is int and x>=0 and x&t.optional==x and (x|t.fixed))
            if x not in losses:
                score=t.choose(x|t.fixed)[0]
                costs=[]
                for root in t.roots:
                    L.charge("terms",len(root))
                    costs.append(t.mass+sum(v[m&x] for m,v in root)-score)
                losses[x]=costs
            return sum(1<<i for i,z in enumerate(losses[x]) if z<=b)
        verify(p,w,k,clause,L)
        for j in range(b+1):lower[j]=max(k,lower[j])
    L.charge("dicts",len(losses))
    return lower

def main():
    ts,W=data()
    cert=json.loads(Path(__file__).with_name("proof.json").read_bytes())
    L=Work()
    dp=[0]*100
    for n,t in ts.items():
        curve=audit(t,cert[str(n)],L)
        dp=[min(v+u for v,u in zip(curve,dp[j::-1])) for j in range(100)]
        L.charge("pairs",5050)
    print("floor",dp)
    print("charges",dict(L))
if __name__=="__main__":main()
