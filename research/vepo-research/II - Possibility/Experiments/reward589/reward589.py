from q588 import *
from closure import _cut,Work as CutWork
from fractions import Fraction
class Rewards:
    def __init__(self,B,A):
        self.D=sorted(B)
        self.A=list(A)
        self.W=list(A.values())
        assert all(v>0 for v in self.W)
        self.arcs=[(-(i+1),len(B)+1+k) for k,g in enumerate(A) for i,j in enumerate(self.D) if j in g]
        self.P={j:sum(1<<i for i,g in enumerate(A) if j in g) for j in self.D}
        self.w=Work()
        self.cut=CutWork()
        self.a=Image(self.P,self.w)
        self.choices=[]
        for h,T,C in self.a.tables:
            L=[j for j,m in self.P.items() if m&h]
            self.choices.append([(frozenset(j for j in L if self.P[j]&m==self.P[j]),self.charge(m)) for m in T])
    def charge(self,m):
        return sum(self.W[i] for i in bits(m))
    def cost(self,S):
        return self.charge(join(self.P[j] for j in S))
    def flow(self,R,d):
        assert d>0 and min(R.values())>=0
        gains=[R[j] for j in self.D]+[-d*v for v in self.W]
        gain,mask,adj,pending=_cut(gains,self.arcs,0,0,self.cut)
        assert not pending
        S=frozenset(j for i,j in enumerate(self.D) if mask>>i&1)
        assert gain==sum(R[j] for j in S)-d*self.cost(S)
        return gain,S
    def direct(self,R,d):
        total=sum(R[j] for j in self.a.free)
        for choices in self.choices:
            self.w.charge('direct',len(choices))
            total+=max(sum(R[j] for j in S)-d*v for S,v in choices)
        return total
    def greedy(self,R,d):
        seen=set()
        paid=0
        while True:
            self.w.charge('greedy',len(self.D))
            L={j for j in self.D if j not in seen and R[j]>=d*self.charge(self.P[j]&~paid)}
            if not L:break
            paid|=join(self.P[j] for j in L)
            seen.update(L)
        return sum(R[j] for j in seen)-d*self.charge(paid),seen

def curve(s,W):
    def line(S):return (sum(W[j] for j in S),s.cost(S),S)
    def walk(a,b):
        t=Fraction(b[1]-a[1],b[0]-a[0])
        assert t>0
        R={j:t.numerator*W[j] for j in W}
        d=t.denominator
        gain,S=s.flow(R,d)
        assert s.direct(R,d)==gain
        if gain==t.numerator*a[0]-d*a[1]:return [(t,b)]
        c=line(S)
        assert a[2]<c[2]<b[2]
        return walk(a,c)+walk(c,b)
    low=line(frozenset(s.a.free))
    high=line(frozenset(W))
    return [(Fraction(0),low)]+walk(low,high)
def main():
    p,C,J,ix,D,trans,P,M,B,A=domain()
    s=Rewards(B,A)
    N=p.a.total
    W={j:p.chunks[j][4] for j in B}
    q=curve(s,W)
    print('curve',len(q),q[0][1][0],q[-1][1][0],float(q[1][0]/N),float(q[-1][0]/N),s.cut,dict(s.w))
    def check(S,R,d,gain):
        U=D&S
        Y=S.intersection(J).union(*(trans[j] for j in U))
        _,x=ix.model(Y)
        y=assignment(x,join(M[j] for j in U))
        c=cost(p,y)
        live=labels(p.chunks,y)
        actual={j for j in B if live[j]}
        assert S<=actual and all(satisfies(c,y) for c in C)
        assert c==ix.loss+s.cost(S)
        assert gain==sum(R[j] for j in actual)-d*(c-ix.loss)
        s.w.charge('check',len(C)+2*len(p.chunks))
    bad=[]
    for k,(t,(h,v,S)) in enumerate(q):
        assert not k or q[k-1][0]<t and q[k-1][1][2]<S
        u=(t+q[k+1][0])/2 if k+1<len(q) else t+N
        for z in [t,u]:
            d=z.denominator
            R={j:z.numerator*W[j] for j in W}
            g=z.numerator*h-d*v
            assert s.direct(R,d)==g
            check(S,R,d,g)
        greedy,L=s.greedy(R,d)
        assert greedy<=g
        if greedy<g:bad.append(((g-greedy)/(d*N),k,len(S-L),float(u/N)))
    print('bad',len(bad),sorted(bad,reverse=True)[:4],dict(s.w))
    r=Random(589)
    losses=[]
    for k in range(100):
        R={j:N*r.randrange(3*W[j]+1) for j in W}
        g,S=s.flow(R,3)
        assert s.direct(R,3)==g
        check(S,R,3,g)
        greedy,L=s.greedy(R,3)
        assert greedy<=g
        losses.append((g-greedy)/(3*N))
    print('mixed',sum(v>0 for v in losses),max(losses),s.cut,dict(s.w))
    print('json',json.dumps([[t.numerator,t.denominator,h,v,sorted(S)] for t,(h,v,S) in q]))
if __name__=='__main__':main()
