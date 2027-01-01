from moments729 import *
from effect_prices import witness
from random import Random

class Codec(Moments):
    def __init__(self,args):
        self.a=a=Reform(args)
        self.length=len(args[-1])
        self.trace=[]
        if a.bad:
            self.t=None
            return
        seq=order(a)[0]
        super().__init__(seq)
        self.t=self.finish(self.prepare(a,seq))
        self.inverse={abs(t):(j,t<0) for j,t in a.channels.items()}
    def finish(self,buckets):
        if buckets is None:return None
        buckets=self.convert(buckets)
        start=len(self.seq)-len(buckets)+1
        for p,factors in enumerate(buckets[:-1],start):
            i=self.seq[p]
            self.last=p,i,len(self.nodes)
            parts=[self.fork(edge,i) for edge in factors]
            left=scale(self.prod([l for l,h in parts]),atom(self.cost[-i]))
            right=scale(self.prod([h for l,h in parts]),atom(self.cost[i]))
            self.trace.append((i,left,right))
            r=self.op(False,left,right)
            if not r[0]:return None
            assert self.first[r[0]]>p
            self.w.charge("factors",1,2000000)
            buckets[self.first[r[0]]-start].append(r)
        n,d=self.prod(buckets[-1])
        if not n:return None
        assert n==1 and all(t.denominator==1 for t in d)
        return tuple(map(int,d))

    def eval(self,edge,y,w):
        n,d=edge
        if not n:return None
        while n!=1:
            w.charge('lookups',1)
            i,l,h=self.nodes[n]
            n,x=h if y[i] else l
            if not n:return None
            d=bounded(mult(d,x))
        assert all(t.denominator==1 for t in d)
        return tuple(map(int,d))
    def walk(self,best,w,rank=None,delta=None):
        if not self.t or (rank is None)==(delta is None):raise ValueError("empty or ambiguous")
        if delta is not None and any(type(i)!=int or not 0<=i<self.length for i in delta):raise ValueError("ids")
        col=3 if best else 0
        mass=self.t[col]
        fee=self.t[2]
        if rank is not None and (type(rank)!=int or not 0<=rank<mass):raise ValueError("rank")
        y={}
        start=0
        for i,left,right in reversed(self.trace):
            w.charge("steps",1)
            l,r=self.eval(left,y,w),self.eval(right,y,w)
            t=combine(l,r,False)
            assert t and mass%t[col]==0
            unit=mass//t[col]
            low=unit*l[col] if l and (not best or l[2]==t[2]) else 0
            if delta is None:high=rank>=start+low
            else:
                j,neg=self.inverse[i]
                high=(j in delta)^neg
            y[i]=high
            if high:start+=low
            mass=mass-low if high else low
            if not mass:raise ValueError("empty branch")
            fee+=(r if high else l)[2]-t[2]
        w.charge("labels",len(self.a.channels))
        changes=frozenset(self.a.on|{j for j,i in self.a.channels.items() if y[abs(i)]==(i>0)})
        if delta is not None and changes!=delta:raise ValueError("alias mismatch")
        assert mass==1 and (rank is None or start==rank) and (not best or fee==self.t[2])
        return start,changes,fee

def trial(key,args):
    gc.collect()
    memory()
    ix=Codec(args)
    rng=Random(733)
    w=Work()
    direct=Work()
    for best in [False,True]:
        n=ix.t[3 if best else 0]
        ranks=sorted({0,n//2,n-1}|{rng.randrange(n) for _ in range(13)})
        for k in ranks:
            t=ix.walk(best,w,rank=k)
            _,d,fee=t
            assert ix.walk(best,w,delta=d)==t
            bill,old,new,control=witness(*args,d,fee)
            for j,v in control.items():direct.charge(j,v)
            assert bill[2]==sum(old[i]!=new[i] for i in old)
            if key=='double' and k in [0,n//2,n-1]:print("address",best,k,len(d),bill)
        print("ok",key,best,n,len(ranks),dict(w),direct['scan'])
if __name__=='__main__':
    prior=(Path(__file__).parent.parent/"moments729/scope.log").read_text()
    for key,args in cases():
        if 'ok '+str(key)+' ' in prior:trial(key,args)
