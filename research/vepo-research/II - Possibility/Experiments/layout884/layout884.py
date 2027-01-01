from prune883 import *
from collections import Counter
from itertools import product
E=Path(__file__).parent

def layout(bits,local,early,small,w):
    g={i:set() for i in bits}
    for n,p,t in local:
        for i in n|p:g[i].update((n|p)-{i})
    def split(active):
        out=[]
        while active:
            first=active.pop()
            q=[first]
            seen={first}
            while q:
                i=q.pop()
                w.charge('separator',len(g[i])+1)
                s=g[i]&active
                seen.update(s);q.extend(s)
                active-=s
            out.append(seen)
        return out
    def walk(V):
        if len(V)<=1:return sorted(V)
        def score(i):
            return max(map(len,split(V-{i}))),-len(g[i]&V),i
        p=min(V,key=score)
        order=sorted(split(V-{p}),key=lambda c:(len(c) if small else -len(c),min(c)))
        rest=[i for c in order for i in walk(c)]
        return ([p]+rest if early else rest+[p])
    seq=walk(set(bits))
    assert sorted(seq)==sorted(bits)
    return seq

class Ordered(Descend):
    def __init__(self,bits,local,W,cap,w,first):
        ext=sorted(set().union(*(t for n,p,t in local)))
        if len(bits)+len(ext)>256 or cap>64:raise OverflowError('scope')
        self.work,self.cap=w,cap
        self.n=len(bits)+len(ext)
        self.ids=ext+bits if first else bits+ext
        self.pos={v:j for j,v in enumerate(self.ids)}
        self.cost=[W[i] if i in bits else cap+1 for i in self.ids]
        size=len(self.ids)
        self.nodes=[(size,0,0),(size,1,1)]
        self.pool={}
        self.memo={}
        self.legal=self.static(local)
        self.layers=[self.legal]
        empty=self.cube({self.pos[i]:False for i in bits})
        assert self.apply('and',empty,self.legal)==empty
        for _ in range(self.n+1):
            root=self.layers[-1]
            isolated=self.orphans(root,0)
            bad=self.apply('diff',isolated,empty)
            if not bad:return
            self.layers.append(self.apply('diff',root,bad))
        assert False

def trial884(bits,local,W,cap,tag,r):
    early,small,first=map(int,tag)
    w=r['work']=Budget()
    seq=layout(bits,local,early,small,w)
    dd=Ordered.__new__(Ordered)
    try:
        dd.__init__(seq,local,W,cap,w,first)
        r['cuts']=list(dd.exclusions())
    except OverflowError as exc:
        r['unknown']=str(exc)
        r['stage']='extract' if w['exclusion'] else 'dead' if hasattr(dd,'legal') else 'legal'
    if hasattr(dd,'layers'):r['layers']=[stats(dd,x) for x in dd.layers]
    r.update(nodes=len(dd.nodes),memo=len(dd.memo),types=Counter(k[0] for k in dd.memo))
    return dd

if __name__=='__main__':
    for z,A,C,H,K,cap,G,rules,W,pins,jobs,w in tasks():
        if z['key']!=16:continue
        for sign,bits,local,ext in jobs:
            counts={}
            for tag in map(''.join,product('10',repeat=3)):
                gc.collect()
                r=dict(tag=tag,sign=sign)
                dd=trial884(bits,local,W,cap,tag,r)
                for j,(n,_) in enumerate(r.get('layers',[])):
                    assert counts.setdefault(j,n)==n
                if 'unknown' not in r:
                    r['ends']=[valid(dict.fromkeys(W,v),r['cuts']) for v in [False,True]]
                print(json.dumps(r,sort_keys=True),flush=True)
                del dd
