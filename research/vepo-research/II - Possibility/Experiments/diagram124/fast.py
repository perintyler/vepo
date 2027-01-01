from diagram import *
class Fast(DD):
    def __init__(self,w):
        super().__init__(w)
        self.count=cache(self.count)
        self.memo={}
    def drop(self,u,b):
        if not self.support[u]&b:return u
        j,l,h=self.nodes[u]
        if j==b:return l
        k=(u,b)
        if k not in self.memo:
            self.w.add('cof',1,500000)
            self.memo[k]=self.make(j,self.drop(l,b),self.drop(h,b))
        return self.memo[k]
    def count(self,u):
        self.w.add('dp2',1,100000)
        if not self.whole[u]:return 0
        if u==1:return 1
        available=self.support[u]
        n=available.bit_count()
        self.w.add('arcs',n,5000000)
        x=u
        while x>1:
            b,l,x=self.nodes[x]
            if not self.whole[l]:available^=b
        children=Counter(self.drop(u,b) for b in bits(available))
        return sum(m*self.lift(v,n-1) for v,m in children.items())

def compact(f,x,need,terms):
    common=set(m for m,i in terms if (m,1-i) in terms and m.bit_count()==1)
    for m in common:
        v=min(terms[m,0],terms[m,1])
        need-=v
        for i in (0,1):
            terms[m,i]-=v
            if not terms[m,i]:del terms[m,i]
    return need,terms

def setup2(d,f,L,xmax):
    need,terms=compact(f,xmax,*compile_rules(f,L,xmax))
    order=sorted(bits(xmax),key=lambda b:(-sum(w for (m,i),w in terms.items() if m&b),b))
    return build(d,xmax,need,terms,order)
if __name__=='__main__':
    for tag in ['513','604','615','021','216']:
        dp(tag,Fast,setup2)
        gc.collect()
