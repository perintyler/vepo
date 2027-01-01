from pathlib import Path
import hashlib
prior=(Path(__file__).parent.parent/'emit91/test.py').read_bytes()
assert hashlib.sha256(prior).hexdigest()=='2172509637af9c61f45996942df394cb9e5c4bfdf968123e5e1e6f1114ed50d1'
core=prior.decode().split('\nstats=defaultdict')[0]
exec(core)
eager_cross=cross
i=core.index('    for t in range(k//w-1')
j=core.index('    return back[-p:]',i)
exec(core[core.index('def cross('):i]+'''    if not isinstance(index,Memory):
        for t in range(k//w-1,h//w-1,-1):
            m['checks']+=1
            if not index[w][t]:return None
    else:
        def learn(t):
            x=emit(w*t,w*(t+1))
            if not x:return True
            more=bytearray()
            a=w*(t+1)
            while len(more)<p:
                assert a<H
                z=min(H,a+w)
                more.extend(emit(a,z))
                a=z
            m['tested_symbols']+=len(x)
            return x==(x+more[:p])[p:]
        if not index.run(w,h//w,k//w,learn,m):return None
    return back[-p:]
''')
class Memory:
    def __init__(self,n,b):
        self.trees={}
        self.cells=0
        while b<=n:
            size=1<<((n//b-1).bit_length())
            self.trees[b]=bytearray(2*size)
            self.cells+=2*size
            b*=2
    def run(self,w,lo,hi,learn,m):
        if lo>=hi:return True
        tree=self.trees[w]
        def walk(v,l,r):
            m['nodes']+=1
            if tree[v]==1:return True
            if tree[v]==2 and lo<=l and r<=hi:
                m['cached_no']+=1
                return False
            if r-l==1:
                assert not tree[v]
                ok=learn(l)
                m['learn']+=1
                m['weighted']+=w
                m['neg']+=int(not ok)
                tree[v]=1 if ok else 2
                return ok
            d=(l+r)//2
            hit=(hi<=d or walk(2*v+1,d,r)) and (lo>=d or walk(2*v,l,d))
            left,right=tree[2*v:2*v+2]
            tree[v]=2 if 2 in (left,right) else int(left==right==1)
            return hit
        return walk(1,0,len(tree)//2)
tot=Counter()
def trial(label,s,b,Q):
    mem=Memory(len(s),b)
    assert mem.cells<8*len(s)/b
    setup=Counter()
    full=build(s,b,setup)
    charges=Counter()
    ks=classify(s)
    assert ks
    for i,E in enumerate(Q):
        child=s
        for a,z,u in reversed(E):child=child[:a]+u+child[z:]
        kc=classify(child)
        expected=bool(kc and kc[0]==ks[0])
        m=Counter()
        v=indexed(len(s),s.__getitem__,E,m,mem,b)
        q=Counter()
        e=indexed(len(s),s.__getitem__,E,q,full,b)
        u=Counter()
        d=sparse(len(s),s.__getitem__,E,u)
        assert expected==v==e==d,(label,i,E)
        m.update(plain=u['old'],eager=q['old'],flags_read=q['checks'],target=len(child),queries=1,yes=int(v))
        charges.update(m)
        if i in (0,1,len(Q)-1):
            print(label,i,'old vs eager vs plain',m['old'],q['old'],u['old'],'learn negative nodes',m['learn'],m['neg'],m['nodes'])
        if i==1 and E==Q[0]:assert m['learn']==0
    known=0
    for w,tree in mem.trees.items():
        for j,flag in enumerate(tree[len(tree)//2:]):
            if flag:
                assert (flag==1)==full[w][j]
                known+=1
    assert known==charges['learn']
    tot.update(charges)
    tot.update(parents=len(s))
    print(label,mem.cells,dict(setup),dict(charges))
def shifted(a,b,p):
    assert b-a>p
    return [(a,a,b' '*p),(b-p,b,b'')]
s=b'qq '+b' '*8192+b'!'
Q=[shifted(64,8100,p) for p in [1,1,3,8,17,23,31,32,33,34,2,4]]
Q+= [shifted(64+i,8100-i,(i%31)+1) for i in range(32)]
trial('sweep',s,32,Q)
bad=s[:4040]+b'.'+s[4041:]
trial('outlier',bad,32,Q)
trial('short',bad,32,[shifted(4008,4062,2)]*2)
trial('disjoint',s,32,[shifted(5+i*512,510+i*512,1) for i in range(16)])
trial('aligned',s,32,[[(1,2,b'Q'+b'x'*i)] for i in range(24)])
rng=random.Random(924)
x=b'qq '+bytes(rng.choices(b'  .',k=8192))+b'!'
trial('random',x,32,Q)
names=b'qq '+b''.join(b'q'+b'A'*rng.randint(1,62)+b' ' for _ in range(160))+b'!'
last=[z.start() for z in re.finditer(rb'q\w+ ',names)]
E=[[(3,3,b'qB '*p),(last[-p],len(names)-1,b'')] for p in [1,1,2,3,4,5,6,8,9,1,3,5]]
trial('markers',names,16,E)
print(dict(tot))
assert tot['queries']<=50000 and tot['parents']<=2000000
