from induced import *

class FirstFixed:
    def __init__(self,d,F,w):
        self.d,self.F,self.w=d,F,w
        self.B=sum(max(0,v) for v in d.values())
        self.A=sorted(edge_masks(F))
        self.X=union(self.A)|sum(j for j,v in d.items() if v)
        self.n=self.X.bit_count()
        self.width=max(1,len(d).bit_length())
        self.e={v:1<<(i*self.width) for i,v in enumerate(sorted(set(d.values())))}
        self.bins={k:v for v,k in self.e.items()}
        self.mask=(1<<self.width)-1
        self.profile=cache(self.profile)
        self.legal=cache(self.legal)
        self.details=cache(self.details)
    def profile(self,u):
        d,F=self.d,self.F
        self.w.add('scans',len(F)+len(self.A)*u.bit_count(),50000000)
        score=sum(max(0,d[j]) for j in bits(u))-toll(d,F,u)
        kids=[]
        for j in bits(u):
            v=u^j
            a=union(m for m in self.A if m&v==m)
            kids.append((a,sum(self.e[d[b]] for b in bits(v^a))))
        return score,kids
    def details(self,h):
        n=g=0
        out=[]
        while h:
            a=h&-h
            place=1<<(((a.bit_length()-1)//self.width)*self.width)
            k=h//place&self.mask
            g+=k*self.bins[place]
            n+=k
            out.append((place,k))
            h-=place*k
        return n,g,out
    def legal(self,u,h):
        self.w.add('path',1,1000000)
        n,g,hist=self.details(h)
        score,kids=self.profile(u)
        if score+g>0:return 0
        if not (u or h):return 1
        return self.drop(u,h)
    def drop(self,u,h):
        n,g,hist=self.details(h)
        score,kids=self.profile(u)
        self.w.add('steps',len(kids)+len(hist),20000000)
        return sum(self.legal(v,h+a) for v,a in kids)+sum(k*self.legal(u,h-place) for place,k in hist)

    def poly(self,R,A,budget):
        self.w.add('calls',1,300000)
        if budget<=0:return {}
        d=self.d
        self.w.add('scans',len(A),50000000)
        forced=union(m for m in A if m.bit_count()==1)
        R&=~forced
        shift=sum(max(0,d[j]) for j in bits(forced))
        budget-=shift
        if budget<=0:return {}
        live=tuple(m for m in A if not m&forced and sum(max(0,-d[j]) for j in bits(m))<budget)
        inc=Counter(j for m in live for j in bits(m))
        linked=sum(inc)
        if inc:
            b=max(inc,key=inc.get)
            v=d[b]
            p=self.poly(linked^b,tuple(m for m in live if not m&b),budget-max(0,v))
            q=self.poly(linked^b,tuple(m&~b for m in live),budget-max(0,-v))
            self.w.add('terms',len(p)+len(q),12000000)
            result=Counter({(h,c+max(0,v)):t for (h,c),t in p.items()})
            for (h,c),t in q.items():result[h+self.e[v],c+max(0,-v)]+=t
        else:result={(0,0):1}
        for v,k in sorted(Counter(d[j] for j in bits(R^linked)).items(),key=lambda p:-abs(p[0])):
            nxt={}
            for (h,c),t in result.items():
                for i in range(k+1):
                    cost=c+(max(0,-v)*i+max(0,v)*(k-i))
                    if cost>=budget:continue
                    self.w.add('terms',1,12000000)
                    key=h+i*self.e[v],cost
                    nxt[key]=nxt.get(key,0)+t*comb(k,i)
            result=nxt
        return {(h,c+shift):t for (h,c),t in result.items()} if shift else result
    def solve(self):
        if not self.B:return factorial(len(self.d))
        seen=unions(self.d,self.F,self.B,self.w)
        fail=0
        for u in sorted(seen):
            budget=self.B-toll(self.d,self.F,u)
            A=tuple(m&~u for m in self.A if m&~u)
            p=self.poly(self.X^u,A,budget)
            for (h,c),mult in p.items():
                score=budget-c
                if score>max(self.e):continue
                n,g,hist=self.details(h)
                assert score==self.profile(u)[0]+g and score>0
                fail+=self.drop(u,h)*mult*factorial(self.n-n-u.bit_count())
                self.w['types']+=1
        return (factorial(self.n)-fail)*(factorial(len(self.d))//factorial(self.n))
