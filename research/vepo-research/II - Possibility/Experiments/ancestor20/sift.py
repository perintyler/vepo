from census import *
from collections import Counter

class Sift:
    def __init__(self,m,root):
        self.order=list(m.level)
        self.root=root
        self.rows=[{} for _ in self.order]
        self.external=Counter([root])
        self.next=len(m.nodes)
        self.work=0
        self.swaps=0
        for v in range(root,0,-1):
            if self.external[v]:
                k,l,r,d=m.nodes[v]
                self.rows[k][v]=(l,r,d)
                self.external.update([l,r])
        self.size=sum(map(len,self.rows))

    def swap(self,k):
        # Each node with an external reference retains its ID. Any normalized
        # function testing x depends on x, so can't equal an old pure-y node.
        x,y=self.rows[k:k+2]
        self.work+=len(x)+len(y)
        self.swaps+=1
        self.order[k],self.order[k+1]=self.order[k+1],self.order[k]
        for p,q,_ in x.values():
            self.external[p]-=1
            self.external[q]-=1
        top={v:row for v,row in y.items() if self.external[v]}
        for v,(p,q,_) in y.items():
            if v not in top:
                del self.external[v]
                self.external[p]-=1
                self.external[q]-=1
        low={}
        def make(row,v=None):
            if row not in low:
                if v is None:
                    v=self.next
                    self.next+=1
                low[row]=v
                i,j,_=row
                self.external[i]+=1
                self.external[j]+=1
            return low[row]
        for v,(p,q,d) in x.items():
            if p not in y and q not in y:
                assert make((p,q,d),v)==v
        for v,(p,q,d) in x.items():
            if p not in y and q not in y: continue
            a,b,u=y.get(p,(p,p,0))
            c,e,w=y.get(q,(q,q,0))
            l=a if a==c and not d else make((a,c,d))
            h=b if b==e and not d+w-u else make((b,e,d+w-u))
            assert l!=h or u
            top[v]=(l,h,u)
            self.external[l]+=1
            self.external[h]+=1
        self.size+=len(top)+len(low)-len(x)-len(y)
        self.rows[k:k+2]=[top,{v:t for t,v in low.items()}]
        assert self.size<100000
    def sweep(self,active):
        priority=sorted(self.order[:active],key=lambda i:-len(self.rows[self.order.index(i)]))
        for v in priority:
            if self.work>7300000: break
            pos=self.order.index(v)
            best=(self.size,pos)
            def move(to,explore=True):
                nonlocal pos,best
                while pos!=to:
                    step=1 if pos<to else -1
                    self.swap(min(pos,pos+step))
                    pos+=step
                    if self.size<best[0]: best=(self.size,pos)
                    if explore and self.size>2*best[0]: break
            for direction in ([0,active-1] if pos<active//2 else [active-1,0]):
                move(direction)
                move(best[1],False)
                assert best[0]==self.size
            assert self.work<=8000000
    def result(self):
        m=Manager(self.order)
        remap={0:(0,0)}
        for k in reversed(range(len(self.rows))):
            for i,(l,h,d) in self.rows[k].items():
                remap[i]=m.node(k,remap[l],(d,remap[h][1]))
                assert remap[i][0]==0
        assert len(m.table)==self.size
        return m,remap[self.root][1]

def optimized():
    n,r,e,seq=data()
    m,root,reach,free=setup(n,r,seq)
    s=Sift(m,root)
    print('initial',s.size)
    for _ in range(2):
        s.sweep(n-len(free))
        print('sift',s.size,s.work,s.swaps,s.order)
    a,b=s.result()
    return a,b,reach,free
if __name__=='__main__':
    m,root,reach,free=optimized()
    for method in ('single','cone'):
        b=Membership(m)
        try:
            out=b.derive(root,reach,free,method)
            print(method,'ok',len(b.table),b.calls,b.flushes)
        except Stop as ex: print(method,'stop',ex,len(b.table),b.calls,b.flushes)
