from memo494 import *

class Reduced(Solver):
    def nonneg(self,C,depth):
        c=C.get(1,0)
        self.L.charge('bounds',len(C))
        if c+sum(v for q,v in C.items() if q>1 and v<0)>=0:return True
        if not depth or self.value(C,0)<0:return False
        weights=Counter()
        for q,v in C.items():
            if q==1 or not v:continue
            scope=reduce(or_,self.influence(q))
            self.L.charge('votes',scope.bit_count())
            for k in bits(scope):weights[k]+=abs(v)
        k=max(weights,key=weights.get)
        return all(self.nonneg(self.fix(C,k,x),depth-1) for x in (0,k))
    def stronger(self,C,depth):
        chosen=fixed=0
        for k in bits(reduce(or_,(reduce(or_,self.influence(q)) for q in C),0)):
            R=self.fix(C,k,k)
            R.subtract(self.fix(C,k,0))
            delta={q:v for q,v in R.items() if v}
            if self.nonneg(delta,depth):fixed|=k
            elif self.nonneg({q:-v for q,v in delta.items()},depth):
                fixed|=k
                chosen|=k
        return fixed,chosen
    def profile(self,C,detail):
        groups=defaultdict(list)
        for q,w in C.items():groups[reduce(or_,self.influence(q))].append((q,w))
        work=sum((1<<s.bit_count())*len(r) for s,r in groups.items())
        rows=sum(1<<s.bit_count() for s in groups)
        G=set(groups)
        pool=reduce(or_,G,0)
        width=0
        extra=0
        while bitsleft:=reduce(or_,G,0):
            self.L.charge('profile',len(G)*bitsleft.bit_count())
            def bag(k):return reduce(or_,(s for s in G if k&s),0)
            k=min(bits(bitsleft),key=lambda k:bag(k).bit_count())
            m=bag(k)^k
            width=max(width,m.bit_count()+1)
            H={s for s in G if k&s}
            G=G-H|{m}
            rows+=1<<m.bit_count()
            extra+=len(H)<<(m.bit_count()+1)
        if detail:print('profile',pool.bit_count(),len(C),len(groups),width,rows,work,extra,C.get(1,0),flush=True)
        return groups if rows<=400000 and max(work,extra)<=40000000 else None
    def optimize(self,C,detail=False):
        mask=0
        for depth in [0,1,2,3,4]:
            while True:
                R=C.copy()
                R.pop(1,None)
                if not R:return C.get(1,0),mask
                fixed,ones,k=self.choose(R)
                if not fixed:fixed,ones=self.stronger(R,depth)
                if not fixed:break
                assert ones&~fixed==0
                mask|=ones
                C=self.fix(C,fixed,ones)
                if detail:print('fix',depth,fixed.bit_count(),ones.bit_count(),len(C),flush=True)
            G=self.profile(C,detail)
            if G is not None:
                tables={}
                for s,items in G.items():
                    self.L.charge('rows',1<<s.bit_count(),400000)
                    self.L.charge('expand',len(items)<<s.bit_count())
                    tables[s]={x:sum(w*self.truth(q,x) for q,w in items) for x in subsets(s)}
                z,x=solve(tables,self.L)
                return z,mask|x
        return None

def main():
    W,A,L=Work(),Work(),Work()
    P=scores(sys.argv[1],W,A)
    origin=611001561649754259943607527477834775100791199
    d=Reduced(L)
    try:
        C=d.fees(convert(P,origin,L))
        result=d.optimize(C,True)
        if result:
            z,x=result
            assert z==d.value(C,x)
            v=measure(convert(P,x^origin,L),L)
            assert v[0]==z
            print('optimum',v,x^origin)
        else:print('wide')
    except OverflowError as e:print("cap",str(e))
    finally:print(dict(L))
if __name__=='__main__':main()
