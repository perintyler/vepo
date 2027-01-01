"""Incremental support of guarded majority candidates over hidden partitions."""
import random,sys,json
from pathlib import Path
from collections import defaultdict,Counter
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'atlas24'))
from atlas import accepts,oracle_for,witness,discover,random_tree,crossed,selector

class Dyadic:
    def __init__(self,n,w):
        self.w=w;self.d=(n+1).bit_length()
        self.children=[(),()];self.table={}
        self.zero=[0];self.one=[1]
        for k in range(self.d):
            self.zero.append(self.pair(self.zero[k],self.zero[k]))
            self.one.append(self.pair(self.one[k],self.one[k]))
    def pair(self,l,r):
        key=l,r
        self.w['intern']+=1
        if key not in self.table:
            self.table[key]=len(self.children);self.children.append(key)
        return self.table[key]
    def add(self,root,power,sign):
        full,empty=(self.one,self.zero) if sign==1 else (self.zero,self.one)
        def step(node,k,p):
            self.w['nodes']+=1
            if not p and node==full[k]:return empty[k],True
            if not k:return full[0],False
            lo,hi=self.children[node]
            h=1<<(k-1)
            if p>=h:hi,carry=step(hi,k-1,p-h)
            else:
                lo,carry=step(lo,k-1,p)
                if carry:hi,carry=step(hi,k-1,0)
            return self.pair(lo,hi),carry
        result,over=step(root,self.d,power)
        assert not over
        return result
    def cmp(self,x,y):
        if x==y:return 0
        for _ in range(self.d):
            self.w['cmp']+=1
            a,b=self.children[x];c,d=self.children[y]
            x,y=(b,d) if b!=d else (a,c)
        return 1 if x>y else -1
    def decode(self,root,k):
        if k==0:return root
        a,b=self.children[root]
        return self.decode(a,k-1)+(self.decode(b,k-1)<<(1<<(k-1)))

class Guard:
    def __init__(self,n,posts,w):
        self.bits=[0]*n;self.posts=posts;self.w=w;self.misses=[];self.blocked=0
    def setbit(self,i,b):
        if self.bits[i]==b:return
        self.bits[i]=b;self.w['flips']+=1
        for j,v in self.posts[i]:
            self.w['updates']+=1
            if not self.misses[j]:self.blocked-=1
            self.misses[j]+= -1 if b==v else 1
            if not self.misses[j]:self.blocked+=1
    def install(self,c):
        total=sum(self.bits[i]!=b for i,b in c)
        self.misses.append(total);self.w['guard_init']+=len(c)
        if not total:self.blocked+=1
    def candidate(self):
        assert not self.blocked
        return sum(b<<i for i,b in enumerate(self.bits))

def search(n,oracle,seed,sketches=0,check=False):
    rng=random.Random(seed);w=Counter()
    tree=Dyadic(n,w)
    zero=tree.zero[-1]
    origin=tree.add(zero,n,1)
    mass=origin;residue=pow(2,n,3)
    low=zero;high=tree.add(origin,n,1)
    moments=[origin]*n
    buckets=Counter({origin:n})
    posts=[[] for _ in range(n)]
    known={}
    guards=[Guard(n,posts,w) for _ in range(1+3*sketches)]
    proj=[[rng.randrange(3) for _ in range(n)] for _ in range(sketches)]
    cov=[[0]*n for _ in range(sketches)]
    for k,r in enumerate(proj):
        for i,a in enumerate(r):
            for h in range(3):guards[1+3*k+h].setbit(i,int(h*a%3==1))
    while mass!=zero:
        if check:
            for g in guards:
                point=sum(b<<i for i,b in enumerate(g.bits))
                assert g.blocked==sum(accepts(c,point) for c in known)
            assert all(0<=tree.decode(t,tree.d)<=2<<n for t in moments)
        f=buckets[low]+buckets[high]
        full=mass==tree.add(zero,n-f,1)
        if full:w['full_face']+=1
        if not guards[0].blocked:
            w['primary']+=1;x=guards[0].candidate()
        else:
            assert not full
            for k in range(sketches):
                g=guards[1+3*k+residue]
                if not g.blocked:
                    x=g.candidate();w['modular']+=1;break
            else:x=witness(n,known,w)
        c,label=oracle(x)
        assert c not in known and accepts(c,x)
        p=n-len(c);q=pow(2,p,3)
        mass=tree.add(mass,p,-1);low=tree.add(low,p,1);high=tree.add(high,p,-1)
        residue=(residue-q)%3
        dot=[sum((2*b-1)*r[i] for i,b in c)%3 for r in proj]
        for i,b in c:
            s=2*b-1
            buckets[moments[i]]-=1
            moments[i]=tree.add(moments[i],p,-s)
            buckets[moments[i]]+=1
            v=tree.cmp(moments[i],origin)
            guards[0].setbit(i,int(v>0))
            for k,r in enumerate(proj):
                cov[k][i]=(cov[k][i]-q*s*(dot[k]-s*r[i]))%3
                w['scatter']+=1
                for h in range(3):
                    desired=int(v>0 if v else (cov[k][i]+h*r[i])%3==1)
                    guards[1+k*3+h].setbit(i,desired)
        for g in guards:g.install(c)
        for i,b in c:posts[i].append((len(known),b))
        known[c]=label;w['calls']+=1;w['literals']+=len(c)
    w['distinct_nodes']=len(tree.children)
    return known,w
def hidden(order,bits):
    trace=[]
    cells={}
    for i,b in zip(order,bits):
        cells[tuple(sorted(trace+[(i,1-b)]))]=len(trace)
        trace.append((i,b))
    cells[tuple(sorted(trace))]=len(trace)
    return cells

def opposed(n):
    cells={}
    for b in [0,1]:
        face=hidden(range(n-1),[b]*(n-1))
        for c,label in face.items():cells[c+((n-1,b),)]=(b,label)
    return cells

def parallel(n,d):
    return {tuple(sorted([(n-d+j,(a>>j)&1) for j in range(d)]+list(c))):(a,label)
        for a in range(1<<d) for c,label in hidden(range(n-d),[(a>>j)&1 for j in range(n-d)]).items()}

def run():
    seed=251219;rng=random.Random(seed);counters=defaultdict(Counter)
    def case(parts,n,kind,tag=None):
        results=[]
        oracle=oracle_for(parts)
        for num in [0,3]:
            found,w=search(n,oracle,seed+n,num,not tag)
            assert found==parts
            assert w['calls']==len(parts)
            if kind=='chain' and num==0:
                assert w['primary']==w['calls']
                assert w['flips']<=2*n
                assert w['updates']<=2*w['literals']
            counters[kind+str(num)]+=w
            results.append(w)
        if tag:
            ground,det=discover(n,oracle,seed,'conditional')
            assert ground==parts
            print(json.dumps([tag,n,len(parts),*results,det]))
    for _ in range(450):
        n=rng.randrange(1,11)
        case(hidden(rng.sample(range(n),rng.randrange(n+1)),[rng.randrange(2) for _ in range(n)]),n,'chain')
    for _ in range(200):
        n=rng.randrange(1,8)
        parts=random_tree(rng,n,n)
        case({tuple(sorted(c)):l for c,l in parts.items()},n,'tree')
    for _ in range(100):
        n=rng.randrange(3,10)
        perm=rng.sample(range(n),n);mask=rng.randrange(1<<n)
        cells=opposed(n)
        case({tuple(sorted((perm[i],b^((mask>>i)&1)) for i,b in c)):l for c,l in cells.items()},n,'opposed')
    for _ in range(200):
        n=rng.randrange(1,25)
        tree=Dyadic(n,Counter());root=tree.zero[-1];val=0
        for step in range(50):
            p=rng.randrange(n+1)
            s=1 if val<1<<p else -1 if val+(1<<p)>=2<<n else rng.choice([-1,1])
            old=root;root=tree.add(root,p,s)
            assert tree.cmp(root,old)==s
            val+=s<<p
            assert tree.decode(root,tree.d)==val
    print(json.dumps(counters))
    for n in [12,80,256]:
        case(hidden(range(n),[0]*n),n,'chain','zero-tail')
    case(opposed(80),80,'opposed','opposed')
    case(parallel(40,3),40,'parallel','selector-last')
    case(crossed(3),9,'crossed','crossed')
    case({tuple(sorted(c)):v for c,v in selector(6).items()},70,'selector','selector')
    for n in [2,6,8]:
        case({tuple((j,(i>>j)&1) for j in range(n)):i for i in range(1<<n)},n,'points','points')
if __name__=='__main__':run()

