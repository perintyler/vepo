from width882 import *
from route_components import reachable
E=Path(__file__).parent

class Descend(Image):
    def __init__(self,bits,local,W,cap,w):
        ext=sorted(set().union(*(t for n,p,t in local)))
        if len(bits)+len(ext)>256 or cap>64:raise OverflowError('scope')
        self.work,self.cap=w,cap
        self.n=len(bits)
        self.ids=bits+ext
        self.pos={v:j for j,v in enumerate(self.ids)}
        self.cost=[W[i] for i in bits]+[cap+1]*len(ext)
        size=len(self.ids)
        self.nodes=[(size,0,0),(size,1,1)]
        self.pool={}
        self.memo={}
        self.legal=self.static(local)
        self.layers=[self.legal]
        empty=self.cube({j:False for j in range(self.n)})
        assert self.apply('and',empty,self.legal)==empty
        for _ in range(self.n+1):
            root=self.layers[-1]
            isolated=self.orphans(root,0)
            bad=self.apply('diff',isolated,empty)
            if not bad:return
            self.layers.append(self.apply('diff',root,bad))
        assert False

    def static(self,local):
        width=(len(local)+63)//64
        self.work.charge('maskwords',3*width*len(self.ids),2000000)
        win=[[0,0,0] for i in self.ids]
        for j,(a,b,t) in enumerate(local):
            for i in a:win[self.pos[i]][0]|=1<<j
            for i in b|t:win[self.pos[i]][1]|=1<<j
            win[max(self.pos[i] for i in a|b|t)][2]|=1<<j
        def build(i,live):
            if not live:return 1
            key='build',i,live
            if key not in self.memo:
                self.work.charge('maskwords',width,2000000)
                a,b,end=win[i]
                lo,hi=live&~a,live&~b
                low=0 if lo&end else build(i+1,lo)
                high=0 if hi&end else build(i+1,hi)
                self.save(key,self.node(i,low,high))
            return self.memo[key]
        return build(0,(1<<len(local))-1)

    def remove(self,x,y,k):
        # x minus upward image of y, with stutters allowed
        self.work.charge('remove',1)
        if not x or x==y or y==1:return 0
        if not y:return x
        if not k:return self.apply('diff',x,y)
        key='rm',x,y,k
        if key not in self.memo:
            i,a,b=self.nodes[x];j,c,d=self.nodes[y]
            if i>j:a=b=x
            if i<j:c=d=y
            l=min(i,j)
            low=self.remove(a,c,k)
            high=self.remove(b,d,k)
            if self.cost[l]<=k:high=self.remove(high,c,k-self.cost[l])
            self.save(key,self.node(l,low,high))
        return self.memo[key]

    def orphans(self,x,j):
        self.work.charge('orphan',1)
        if not x or j==self.n:return x
        key='dead',x,j
        if key not in self.memo:
            i,a,b=self.nodes[x]
            if i>j:a=b=x
            low=self.orphans(a,j+1)
            high=self.orphans(b,j+1)
            if self.cost[j]<=self.cap:
                high=self.remove(high,a,self.cap-self.cost[j]) if a!=b else 0
            self.save(key,self.node(j,low,high))
        return self.memo[key]

def trial(bits,local,W,cap,r):
    dd=Descend.__new__(Descend)
    w=r['work']=Budget()
    try:
        dd.__init__(bits,local,W,cap,w)
        r['cuts']=list(dd.exclusions())
    except OverflowError as exc:
        r['unknown']=str(exc)
        r['stage']='extract' if w['exclusion'] else 'dead' if hasattr(dd,'legal') else 'legal'
    if hasattr(dd,'layers'):r['layers']=[stats(dd,x) for x in dd.layers]
    r.update(nodes=len(dd.nodes),memo=len(dd.memo))

def tasks():
    for z,A,C,H,K,a,r in specs():
        if z['key'] not in [80,32,16,8]:continue
        w=Budget()
        G,rules,W,pins,jobs=groups(A,C,H,r['peak'],w)
        cap=max(r['peak'],max(W.values()))
        yield z,A,C,H,K,cap,G,rules,W,pins,jobs,w

if __name__=='__main__':
    for z,A,C,H,K,cap,G,rules,W,pins,jobs,w in tasks():
        for sign,bits,local,ext in jobs:
            if sum(W[i] for i in bits)<=cap:continue
            counts=set()
            for tag,seq,width in orders(bits,ext,local,w):
                if tag not in ('natural','dfs'):continue
                gc.collect()
                r=dict(key=z['key'],sign=sign,tag=tag,n=len(bits),cap=cap)
                trial(seq,local,W,cap,r)
                if 'unknown' not in r:
                    counts.add(r['layers'][-1][0])
                    assert len(counts)==1
                    r['ends']=[valid(dict.fromkeys(W,v),r['cuts']) for v in [False,True]]
                    if z['key'] in [80,32] and tag=='natural':
                        image=Image(seq,local,W,cap,Budget())
                        assert stats(image,image.layers[-1])[0] in counts
                print(json.dumps(r,sort_keys=True),flush=True)
