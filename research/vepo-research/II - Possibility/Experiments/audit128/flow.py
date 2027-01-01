from ranks import *
from tryfirst import test
class Audit(FirstFixed):
    def solve(self,expected=None):
        if self.B==0:return factorial(len(self.d))
        n=self.n
        d=self.d
        layers=[Counter() for _ in range(n+1)]
        bad=[0]*(n+1)
        @cache
        def delete(u):
            out=[]
            for b in bits(u):
                x=u^b
                core=0
                for k,m in self.F:
                    if k:
                        if (m&x).bit_count()>1:core|=m&x
                    elif not m&~x:core|=m
                out.append((core,tuple(sorted(d[a] for a in bits(x^core)))))
            return out
        @cache
        def score(u):
            return sum(d[j] for j in bits(u))-sum(
                w*(max(0,(m&u).bit_count()-1) if k else int(m&u==m)) for (k,m),w in self.F.items())
        for u in sorted(unions(d,self.F,self.B,self.w)):
            p=self.poly(self.X^u,tuple(m&~u for m in self.A if m&~u),self.B-toll(d,self.F,u))
            for (h,c),mult in p.items():
                hist=tuple(sorted(v for v,e in self.e.items() for _ in range((h//e)&self.mask)))
                k=len(hist)+u.bit_count()
                assert score(u)+sum(hist)>0
                bad[k]+=mult
                layers[k][u,hist]+=mult*factorial(n-k)
        if expected!=None:
            raw=[0]*(len(self.d)+1)
            for i in range(n+1):
                for j in range(len(self.d)-n+1):raw[i+j]+=bad[i]*comb(len(self.d)-n,j)
            assert raw==expected
            print('ranks ok',sum(raw),max(i for i,x in enumerate(raw) if x),flush=True)
        for k in range(n,0,-1):
            self.w.add('flow',len(layers[k]),3000000)
            assert len(layers[k])<=1000000
            self.w['width']=max(self.w['width'],len(layers[k]))
            nextlayer=layers[k-1]
            for (u,h),weight in layers[k].items():
                self.w.add('moves',k,20000000)
                s=score(u)+sum(h)
                for j,v in enumerate(h):
                    if s<=v:nextlayer[u,h[:j]+h[j+1:]]+=weight
                for child,rest in delete(u):
                    if score(child)+sum(rest)+sum(h)<=0:
                        nextlayer[child,tuple(sorted(h+rest))]+=weight
            layers[k].clear()
        return (factorial(n)-layers[0][0,()])*(factorial(len(d))//factorial(n))

def main(cls):
    test(cls)
    print('tiny ok',flush=True)
    for tag in ['021','615']:
        f,L,lo,x=data(tag)
        expected=ranks(f,L,lo)
        z,d,G,F=inspect(f,L,x)
        n=lo.bit_count()
        s=(x^lo).bit_count()
        w=Limited()
        try:
            algo=cls({j:d[j] for j in bits(lo)},F,w)
            count=algo.solve(expected)
            ans=count*sum(comb(s,i)*(factorial(n+i)//factorial(n))*factorial(f.n-n-i-1) for i in range(s+1))
            assert str(ans)==(base/'prefix127'/('fourth.log' if tag=='021' else 'third.log')).read_text().split('\n'+tag+' ')[1].split()[0]
            print(tag,'match',w,flush=True)
        except OverflowError as ex:print(tag,ex,w,flush=True)
        del algo
        gc.collect()
if __name__=='__main__':main(Audit)
