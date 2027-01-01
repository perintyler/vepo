from pull908 import *
E=Path(__file__).parent

class Vector(tuple):
    def __add__(self,y):return Vector(a+b for a,b in zip(self,y,strict=True))
    def __sub__(self,y):return Vector(a-b for a,b in zip(self,y,strict=True))

class Joint(Pull):
    def __init__(self,index,chunks,queries,w):
        c,e=index.circuits
        z=index.forward
        zero=Vector((0,)*len(queries))
        costs=[]
        constant=[]
        for prices,origin in queries:
            default=index.donor^set(origin)
            cost=Counter()
            fixed=0
            for j,price in enumerate(prices):
                if j in z.signs:
                    t=z.signs[j]
                    cost[-t if j in default else t]+=price
                elif (j in default)!=(j in z.on):
                    fixed+=price
            costs.append(cost);constant.append(fixed)
        cost={t:Vector(z[t] for z in costs) for i in z.visible for t in (i,-i)}
        self.channels=len(queries)
        self.work=w
        self.pool={}
        self.widths=[0]
        self.keys=[None]
        self.cost=cost
        self.trace={}
        A={0:((),zero)}
        for p in c.live:
            w.charge('walk',1)
            op,x,y,f=c.proofs[p]
            _,u,v,g=e.proofs[p]
            a,i=A[x.proof]
            if op=='lit':
                assert f==x.shift and g==u.shift
                A[p]=(a,i+cost[y])
                continue
            b,j=A[y.proof]
            if op=='mul':
                assert f==x.shift+y.shift and g==u.shift+v.shift
                A[p]=(self.bag(a+b),i+j)
            else:
                alpha,beta=x.shift-f,u.shift-g
                gamma,delta=y.shift-f,v.shift-g
                assert min(alpha,beta,gamma,delta)>=0
                wa=self.total(a)+alpha+beta
                wb=self.total(b)+gamma+delta
                W=max(wa,wb)
                l=self.expand(a,W-wa)
                r=self.expand(b,W-wb)
                fee=Vector(map(min,i,j))
                common=Counter(l)&Counter(r)
                shared=tuple(common.elements())
                w.charge('pulled',len(shared))
                left=self.fold((Counter(l)-common).elements()),alpha,i-fee
                right=self.fold((Counter(r)-common).elements()),gamma,j-fee
                size=W-self.total(shared)
                g=self.gate(('plus',size,*sorted([left,right])),size)
                A[p]=self.bag(shared+(g,)),fee
        a,i=A[c.root.proof]
        W=index.distance-self.total(a)-c.root.shift-e.root.shift
        assert W>=0
        self.root=a
        self.answers=A
        self.degree=index.bounds[0]-c.root.shift
        self.output=self.fold(self.expand(a,W+sum(index.bounds)-index.distance))
        self.fee=i+constant
        self.result=None
        if 0<=self.degree<=self.width(self.output):
            row=self.evaluate()[self.degree]
            if row:self.result=[(x[0]+price,*x[1:]) for x,price in zip(row,self.fee)]




    def width(self,i):return self.widths[i]
    def gate(self,key,W):
        if key not in self.pool:
            self.work.charge('gates',1,160000)
            self.pool[key]=len(self.keys)
            self.keys.append(key)
            self.widths.append(W)
        return self.pool[key]

    def evaluate(self):
        def children(i):
            key=self.keys[i]
            if key[0]=='slack':return ()
            if key[0]=='mul':return key[1:]
            return [row[0] for row in key[2:]]
        users=Counter()
        stack=[self.output]
        while stack:
            g=stack.pop()
            if g:
                for i in children(g):
                    users[i]+=1
                    if users[i]==1:stack.append(i)
        w=self.work
        arena={0:[[(0,1,1,1,1)]*self.channels]}
        size=1
        for g in sorted((users.keys()|{self.output})-{0}):
            w.charge('live',128)
            key=self.keys[g]
            n=self.width(g)+1
            w.charge('cells',n,2000000)
            w.charge('computed',1)
            if size+n>450000:raise OverflowError('live cells')
            w['peak']=max(w['peak'],size+n)
            out=[None]*n
            if key[0]=='slack':
                for i in range(n):out[i]=[(0,1,int(i==0),int(i==n-1),0)]*self.channels
            elif key[0]=='mul':
                self.convolve(arena[key[1]],arena[key[2]],out)
            else:
                for i,d,fee in key[2:]:self.accumulate(arena[i],d,fee,out)
            assert out[0] and out[-1]
            if any(z is None or z[1].bit_length()>8192 for row in out if row for z in row):
                raise ValueError('channel')
            arena[g]=out
            size+=n
            for i in children(g):
                users[i]-=1
                if i and not users[i]:size-=len(arena.pop(i))
        return arena[self.output]

    def accumulate(self,values,d,fee,out):
        self.work.charge('sums',len(values))
        for k,row in enumerate(values,d):
            if not row:continue
            if out[k] is None:out[k]=[None]*self.channels
            for i,x in enumerate(row):
                p=x[0]+fee[i]
                z=out[k][i]
                if not z or p<z[0]:out[k][i]=(p,*x[1:])
                elif p==z[0]:out[k][i]=(p,*(a+b for a,b in zip(z[1:],x[1:])))

    def convolve(self,X,Y,out):
        self.work.charge('pairs',len(X)*len(Y))
        self.work.charge('channel_pairs',len(X)*len(Y)*self.channels)
        for i,A in enumerate(X):
            if A is None:continue
            for j,B in enumerate(Y):
                if B is None:continue
                k=i+j
                for t in range(self.channels):
                    p,n,l,h,b=A[t]
                    q,m,u,v,c=B[t]
                    z=out[k][t] if out[k] else None
                    price=p+q
                    if z and price>z[0]:continue
                    count=l*m+(n-l)*v
                    if not count:continue
                    if out[k] is None:out[k]=[None]*self.channels
                    if not z or price<z[0]:out[k][t]=(price,count,l*u,h*v,b*c)
                    else:out[k][t]=(price,z[1]+count,z[2]+l*u,z[3]+h*v,z[4]+b*c)

if __name__=='__main__':
    key=int(sys.argv[1])
    def read(path):return next(s for s in map(json.loads,(E.parent/path).read_text().splitlines()) if s['key']==key)
    z=read('buffer881/data.log')
    prior=read('price897/main.log')
    idx,route,K,r=setup(z)
    tags=['zero','size','old']
    w=r['joint']=Budget()
    try:
        t=Joint(idx,K,[formula_price(tag,K,idx) for tag in tags],w)
        for tag,x in zip(tags,t.result):assert list(x)==prior[tag]['answer']
        r.update(answer=t.result)
    except OverflowError as exc:r.update(error=str(exc))
    print(json.dumps(r,sort_keys=True))
