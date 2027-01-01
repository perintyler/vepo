from fractions import Fraction as F
from math import comb,exp,log,log1p,ceil
from collections import Counter
import sys
balance=250000
def pay(amount):
    global balance
    if not 0<=amount<=balance:raise ValueError('cap')
    balance-=amount

# Integer leaves are terminal sizes. Internal nodes reveal both child sizes.
def example(tag,tree):
    nodes=[]
    leaves=[]
    def descend(v,i):
        if type(v)==int:
            leaves.append((v,1<<len(leaves)))
            return leaves[-1]
        a,x=descend(v[0],i+1)
        c,y=descend(v[1],i+1)
        nodes.append((a+c,x|y,a,c))
        return a+c,x|y
    T,full=descend(tree,0)
    K=max(s for s,_ in leaves)
    live={0:1}
    peak=F(0)
    at=None
    for b in range(1,3*T+1):
        pay(len(live)*len(leaves))
        nxt=Counter()
        for old,n in live.items():
            for s,mask in leaves:nxt[old|mask]+=n*s
        live=nxt
        if b<T:continue
        pay((T+1)+len(nodes)**2+len(live)*(len(nodes)+len(leaves)+4))
        total=T**b
        r=[F(T-s,T)**b for s in range(T+1)]
        q=r[1]
        G=[s*r[s] for s in range(T+1)]
        S=sum(G[s] for s,m in leaves)
        gains=[G[a]+G[c]-G[s] for s,m,a,c in nodes]
        assert min(gains)>=0 and sum(gains)==S
        calc=F()
        for i,(s,x,a,c) in enumerate(nodes):
            for j,(t,y,_,_) in enumerate(nodes):
                if x&y:
                    assert (x&y) in [x,y]
                    cov=r[max(s,t)]/(1-r[max(s,t)])
                else:
                    cov=(r[s+t]-r[s]*r[t])/((1-r[s])*(1-r[t]))
                    assert cov<=0
                calc+=gains[i]*gains[j]*cov
        mean=var=lv=none=F()
        for mask,mass in live.items():
            est=sum(g/(1-r[s]) for (s,x,_,_),g in zip(nodes,gains) if x&mask)
            direct=sum(G[s]/(1-r[s]) for s,x in leaves if x&mask)
            if mask==full:direct=S
            mean+=mass*est
            var+=mass*(est-S)**2
            lv+=mass*(direct-S)**2
            if all(x&mask for s,x,_,_ in nodes):
                assert 0<=est-S<=S*q*q/(1-q*q)
            else:
                none+=mass
        assert mean==total*S and var==total*calc
        assert calc<=5*q**3*S and none<=total*q*S
        if b==T:at=(float(calc/S**2),float(lv/total/S**2))
        peak=max(peak,calc/(q**3*S))
    print(tag,T,K,'variance ratio',float(peak),'relative mse at T',at)

def post():
    for m in [4,8,12]:
        # Only hit optional pair locations observed. Check posterior directly.
        pay((m+1)*(1<<m))
        pop=Counter()
        mask=sum(1<<i for i in range(m) if i%3)
        for h in range(1<<m):
            pop[h&mask,h.bit_count()]+=1
        free=m-mask.bit_count()
        for (obs,bits),n in pop.items():
            assert n==comb(free,bits-obs.bit_count())
        print('posterior',m,len(pop),free)
def scale():
    for k in [2,3,4,8]:
        for d in [16,32,64]:
            pay(8)
            T=2**d
            b=round(T*log(T)/(k+1))
            q=exp(b*log1p(-1/T))
            r=exp(b*log1p(-2/T))
            s=exp(b*log1p(-k/T))
            m=min(T//k,ceil(8/q**2))
            maxS=(T-m*k)*s+m*k*q
            print('late',k,d,'miss',m*r,'relative spacing',2*(q-r)/maxS,'scaled',2*(q-r)/maxS/q**2)

print(sys.version)
for name,t in [('chain',(1,(1,(1,(1,1))))),('equal',((2,2),(2,2))),
               ('mixed',(4,((1,1),2))),('skew',((3,1),(2,1))),
               ('deep',((1,1),((1,1),(1,1)))),('single',(1,2))]:
    example(name,t)
post()
scale()
print('charged',250000-balance)
