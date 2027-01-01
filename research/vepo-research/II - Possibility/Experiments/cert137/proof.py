from complete import *
from order_space import OrderSpace
from migration_order import Scheduler,Budget
from migration_check import verify,require
import ast
def winners():
    rows=(base/'total136'/'first.log').read_text().splitlines()
    for score,witness in zip(rows[::2],rows[1::2]):
        tag=score.split()[1]
        yield tag,int(score.split()[2]),[1<<(v-1) for v in ast.literal_eval(witness.split(' ',2)[-1])]
def envelope(t,order):
    chain=[(0,t.cost(0))]
    x=0
    for j in order:
        if not j&t.U:continue
        x|=j
        y=t.cost(x)
        while len(chain)>=2:
            (r,a),(s,b)=chain[-2:]
            if (b-a)*(x^s).bit_count()<=(y-b)*(s^r).bit_count():break
            chain.pop()
        chain.append((x,y))
    return [a^b for (a,_),(b,_) in zip(chain,chain[1:])]
def checklocal(n,items,w):
    if n>17:raise OverflowError('width')
    k=1<<n
    w['states']+=k
    w['ops']+=n*k*3//2
    w['big']=max(w['big'],n)
    if w['states']>4000000 or w['ops']>40000000:raise OverflowError('table')
    cost=[0]*k
    for side in range(2):
        rewards=[0]*k
        for m,v,t in items:
            if t==side:rewards[m]+=v
        for i in bits(k-1):
            for j in range(k):
                if j&i:rewards[j]+=rewards[j^i]
        for j in range(k):
            cost[j]+= -rewards[j] if side else rewards[k-1]-rewards[k-1-j]
    assert cost[0]==0
    inc=cost[-1]
    for j in range(1,k):
        if cost[j]*n < inc*j.bit_count():raise ValueError('chord')
        cost[j]+=min(cost[j^b] for b in bits(j))
    return inc,cost[-1]
class Proof:
    def __init__(self,w,proposer):
        self.w=w
        self.memo={}
        self.proposer=proposer
    def certify(self,f,x,z,guard=None):
        if x==z:return 0
        w=self.w
        D=x^z
        old,new=Counter(),Counter()
        w['projection']+=len(f.old)+len(f.new)
        for v,t in f.old.items():
            if not v&x and v&z:old[v&D]+=t
        for v,t in f.new.items():
            if not v&~z and v&D:new[v&D]+=t
        add=old.pop(D,0)
        dec=new.pop(D,0) if guard is None else 0
        B=self.proposer(f,x,z,guard)
        w['entries']+=len(B)
        if w['entries']>1000000:raise OverflowError('entries')
        require(all(type(b)==int and b>0 for b in B) and union(B)==D and sum(B)==D)
        offset=f.cost(x)+add
        value=-dec
        prefix=0
        prev=None
        for b in B:
            n=b.bit_count()
            ids={v:1<<j for j,v in enumerate(bits(b))}
            w['projection']+=len(old)+len(new)
            if w['projection']>40000000:raise OverflowError('projection')
            bag=Counter()
            for side,items in enumerate((old,new)):
                for v,t in items.items():
                    if v&b and not (v&(~(prefix|b) if side else prefix)):
                        bag[sum(ids[a] for a in bits(v&b)),side]+=t
            key=n,tuple(sorted((v,t,j) for (v,j),t in bag.items()))
            if key not in self.memo:self.memo[key]=checklocal(*key,w)
            inc,area=self.memo[key]
            slope=Fraction(inc,n)
            if prev!=None:require(slope>=prev)
            prev=slope
            value+=area+n*offset
            offset+=inc
            prefix|=b
            if guard!=None:require(offset-f.cost(x)>=guard*prefix.bit_count())
        require(offset-dec==f.cost(z))
        return value
from order_space import transition
def validate(tag,total,winner,w,fn):
    f,_,L=get(tag)
    p=plan(tag)
    a=sorted(p['order'])
    budget=Budget()
    s=Scheduler(a,f.a,f.b,budget)
    values=list(map(f.cost,accumulate(winner,or_,initial=0)))
    require(sum(values)==total and L==p['lower']==p['upper'])
    verify(a,f.a,f.b,dict(p,order=[a[b.bit_length()-1] for b in winner],misses=values),budget.charge)
    proof=Proof(w,fn)
    rev=orientations(f)[1]
    best=None
    for b in bits(p['core']):
        region=transition(s,p,b)
        if region==None:continue
        lo,hi=region
        free=hi^lo
        neutral=sum(j for j in bits(free) if f.cost(j)==0 and f.cost(f.U^j)==0)
        C=0
        if tag in tags:
            C=f.old.most_common(1)[0][0]&hi
            require(C and not C&~lo)
            O=hi^C
            w['projection']+=O.bit_count()*(C.bit_count()+1)*(len(f.old)+len(f.new))
            tops={j:f.cost(j) for j in bits(C)}
            z=max(f.cost(j|i)-v for j,v in tops.items() for i in bits(O))
            proof.certify(f,O,hi,z)
        for sub in bk.subsets(free^neutral):
            x=lo|sub
            value=proof.certify(f,0,x^C)+proof.certify(f,x^C,x)+proof.certify(rev,0,f.U^(x|b|neutral))
            require(value>=total)
            best=value if best==None else min(best,value)
    require(best==total)
    w['keys']=len(proof.memo)
def propose(winner,f,x,y,guard,w,mode):
    t=residual(f,x,y)
    lighten(t)
    if guard==None:t.new.pop(t.U,None)
    if mode=='flow':
        p=safechain(t,w)
        return [a^b for a,b in zip(p,p[1:])]
    if x==0 and t.U&winner[-1]:
        order=winner[::-1]
    else:order=winner
    return envelope(t,order)
def run():
    for mode in ('order','flow'):
        for tag,val,perm in winners():
            w=Counter()
            try:
                validate(tag,val,perm,w,lambda *args:propose(perm,*args,w,mode))
                print(mode,tag,'ok',w,flush=True)
            except (ValueError,OverflowError) as ex:print(mode,tag,'cap',ex,w,flush=True)
if __name__=='__main__':run()
