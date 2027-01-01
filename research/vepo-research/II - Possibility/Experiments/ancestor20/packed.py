from sift import *
import json,random
from array import array
class Packed(Membership):
    def __init__(self,m):
        super().__init__(m)
        self.limit=5000000
        self.nodes=self
        self.raw=array('Q',[self.n<<40,self.n<<40])
    def __getitem__(self,i):
        x=self.raw[i]
        return x>>40,x>>20&1048575,x&1048575
    def node(self,k,x,y):
        if x==y: return x
        key=k<<40|x<<20|y
        if key not in self.table:
            if len(self.raw)>=500002: raise Stop('nodes')
            self.table[key]=len(self.raw)
            self.raw.append(key)
            self.mass.append((self.mass[x]+self.mass[y])//2)
        return self.table[key]
def saved():
    n,r,e,seq=data()
    row=[x for x in (study/'sift.txt').read_text().splitlines() if x.startswith('sift ')][-1]
    order=ast.literal_eval(row[row.index('['):])
    # The selected sequence happens to keep all equivalent vertices consecutive.
    m,root,reach,free=setup(n,r,[i for i in order if i in seq])
    print('live rebuild',len(m.nodes),m.calls,sum(map(len,Sift(m,root).rows)))
    assert list(m.level)==order
    return m,root,reach,free,n,r,e

def solve(method):
    m,root,reach,free,n,r,e=saved()
    b=Packed(m)
    stage='membership'
    try:
        out=b.derive(root,reach,free,method)
        print(stage,method,'ok',len(b.table),b.calls,b.flushes,flush=True)
        stage='validation'
        rng=random.Random(924)
        for _ in range(160):
            mask=rng.getrandbits(n)
            g=[1 if mask>>i&1 else -1 for i in range(n)]
            score,x=ranked(g,r)[0]
            v=root
            val=sum(g[i-1]>0 for i in free)
            while v:
                k,l,h,w=m.nodes[v]
                v=l
                if g[list(m.level)[k]-1]>0:
                    v=h
                    val+=w
            assert val==score
            assert b.winner(out,mask)==x
        print('flows',160)
        stage='negative'
        neg={i:b.mass[v]-b.join('both',v,b.node(m.level[i],0,1)) for i,v in out.items()}
        print('negative',sum(bool(x) for x in neg.values()),neg)
        stage='six'
        union=0
        for a,j in e:
            union=b.join('or',union,b.join('diff',out[-a],out[j]))
        print(stage,b.mass[union],len(b.table),b.calls)
        assert b.mass[union]==59630013308739763830784
        stage='pairs'
        b.memo.clear()
        b.calls=b.flushes=0
        b.limit=10000000
        counts={}
        for i in reach:
            for j in range(1,i):
                both=b.join('both',out[i],out[j])
                counts[i,j]=b.mass[out[i]]-both
                counts[j,i]=b.mass[out[j]]-both
                for x,y in ((i,j),(j,i)):
                    assert (counts[x,y]==0)==(y in reach[x])
        print(stage,len(counts),b.calls,b.flushes)
        (study/(method+'.json')).write_text(json.dumps(dict(mass=[b.mass[v] for v in out.values()],negative=neg,counts=sorted((i,j,w) for (i,j),w in counts.items())))+'\n')
    except Stop as ex:
        print(stage,method,'stop',ex,len(b.table),b.calls,b.flushes)
        if stage=='pairs': print('reached',i,j)
if __name__=='__main__': solve(sys.argv[2])
