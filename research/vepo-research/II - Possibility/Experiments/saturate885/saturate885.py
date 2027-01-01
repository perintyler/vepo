from layout884 import *
E=Path(__file__).parent

class Saturate(Descend):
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
        self.seed=empty
        self.layers.append(self.solve(self.legal,self.apply('diff',self.legal,empty)))
        self.before=len(self.nodes),len(self.memo)

    def solve(self,x,u):
        self.work.charge('close',1)
        if x==u:return 0
        if not u:return x
        key='reach',x,u
        if key not in self.memo:
            i,a,b=self.nodes[x];j,c,d=self.nodes[u]
            if i>j:a=b=x
            if i<j:c=d=u
            l=min(i,j)
            low=self.solve(a,c)
            if self.cost[l]<=self.cap:
                d=self.remove(d,low,self.cap-self.cost[l])
            high=self.solve(b,d)
            self.save(key,self.node(l,low,high))
        return self.memo[key]

def arrange(bits,local,ext,tag,w):
    if tag=='110':return layout(bits,local,True,True,w)
    return next(v for t,v,width in orders(bits,ext,local,w) if t=='dfs')

def run(bits,local,ext,W,cap,tag,r):
    w=r['work']=Budget()
    seq=arrange(bits,local,ext,tag,w)
    dd=Saturate.__new__(Saturate)
    try:
        dd.__init__(seq,local,W,cap,w)
        r['before']=dd.before
        r['cuts']=list(dd.exclusions())
    except OverflowError as exc:
        r['unknown']=str(exc)
        r['stage']='extract' if hasattr(dd,'before') else 'close' if hasattr(dd,'legal') else 'legal'
    if hasattr(dd,'layers'):r['layers']=[stats(dd,x) for x in dd.layers]
    r.update(nodes=len(dd.nodes),memo=len(dd.memo),types=Counter(k[0] for k in dd.memo))
    return dd

if __name__=='__main__':
    prior={(r['key'],r['n'],r['sign']):r for r in map(json.loads,(E.parent/'prune883/main.log').read_text().splitlines()) if r['tag']=='dfs'}
    for z,A,C,H,K,cap,G,rules,W,pins,jobs,w in tasks():
        for sign,bits,local,ext in jobs:
            if sum(W[i] for i in bits)<=cap:continue
            counts=set()
            for tag in ['110','dfs']:
                gc.collect()
                key=z['key']
                r=dict(key=key,sign=sign,tag=tag,n=len(bits),cap=cap)
                dd=run(bits,local,ext,W,cap,tag,r)
                old=prior[key,len(bits),sign]
                if 'layers' in r:assert r['layers'][0][0]==old['layers'][0][0]
                if 'before' in r:
                    counts.add(r['layers'][-1][0])
                    assert len(counts)==1
                    if 'unknown' not in old:
                        assert old['layers'][-1][0]==r['layers'][-1][0]
                        if tag=='dfs':assert r['cuts']==list(map(tuple,old['cuts']))
                if 'unknown' not in r:
                    r['ends']=[valid(dict.fromkeys(W,v),r['cuts']) for v in [False,True]]
                print(json.dumps(r,sort_keys=True),flush=True)
                del dd
