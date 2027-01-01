from candidates import corpus,Data,select
from extensions import read
from baseline import Baseline,improve
from order_portfolio import optimize,check
from order_edges import Edges
from order_blocks import Work
from migration_order import Scheduler,Budget
from endpoint import Family,bits
from collections import Counter
from itertools import accumulate
from operator import or_
import json,gc
from pathlib import Path
E145=Path(__file__).parent
class Problem(Family):
    def __init__(self,old,new,n,pred):
        self.a,self.b=old,new
        self.n=n
        self.U=(1<<n)-1
        self.old,self.new=Counter(v for v in old if v),Counter(v for v in new if v)
        self.total=self.old.total()
        self.pred=pred
        self.succ={j:sum(k for k,v in pred.items() if v&j) for j in pred}
        self.cover={j:p&~unite(pred[k] for k in bits(p)) for j,p in pred.items() if p}
        assert all((a&b or a==b==0) for a,b in zip(old,new))
    def padded(self,M):
        assert M*len(self.cover)<=1000000
        obj=Problem(self.a,self.b,self.n,self.pred)
        for j,p in self.cover.items():
            obj.old[j]+=M
            obj.new[j|p]+=M
            obj.total+=M
        return obj
    def legal(self,seq):
        x=0
        for j in seq:
            if self.pred[j]&~x:return False
            x|=j
        return x==self.U
def unite(rows):
    r=0
    for x in rows:r|=x
    return r
def graphs145():
    index=read()
    for tag,f,L in corpus():
        r=index[tag]
        groups=r['groups']
        assert f.n==r['n']
        idx={g&-g:1<<i for i,g in enumerate(groups)}
        pred={idx[j]:sum(idx[k] for k in bits(m)) for j,m in r['pred']}
        def convert(row):
            return [sum(1<<i for i,g in enumerate(groups) if m&g) for m in row]
        g=Problem(convert(f.a),convert(f.b),len(groups),pred)
        yield tag,g,f,r
def evaluate(g,p):
    costs=list(map(g.cost,p))
    return max(costs),sum(costs)
def greed(g):
    h=g.padded(g.total+1)
    t=Baseline(h)
    plans=[t.bridge(j) for j in (0,g.U)]
    starts=[evaluate(g,p) for p in plans]
    path=min(plans,key=lambda p:evaluate(g,p))
    for i in range(80):
        if t.w['moves']+g.n*g.n>2000000:break
        nxt=improve(t,path)
        if not nxt:break
        path=nxt
    seq=[x^y for x,y in zip(path,path[1:])]
    assert g.legal(seq) and evaluate(g,path)==evaluate(h,path)
    return starts,evaluate(g,path),seq,t.w
def unconstrained(g):
    try:
        r=optimize(list(range(g.n)),g.a,g.b)
        if r['status']=='certified':
            return r['plan']['upper'],r['total'],g.legal([1<<j for j in r['plan']['order']])
        return r['lower'],r['upper'],'open'
    except (OverflowError,ValueError) as e:return str(e)
def check_edge(g,T):
    work=Work()
    j=select(g)
    s=Scheduler(list(range(g.n)),g.a,g.b,Budget())
    h=g.padded(T)
    s.start,s.finish,s.varying=h.old,h.new,h.total
    try:
        d=Edges(s,j,work)
        n=d.solve(T-1) if T else 0
        return j.bit_length(),n,work['keys'],h.total
    except OverflowError as e:return j.bit_length(),str(e),work['keys'],h.total
def run():
    out={}
    for tag,g,f,r in graphs145():
        starts,best,seq,w=greed(g)
        cost=[f.cost(m) for m in accumulate((r['groups'][v.bit_length()-1] for v in seq),or_,initial=0)]
        assert best==(max(cost),sum(cost))
        trial=unconstrained(g)
        bound=check_edge(g,best[0])
        out[tag]=dict(greedy=starts,best=best,order=seq,work=w,free=trial,pivot=bound)
        print(tag,g.n,len(g.cover),starts,best,trial,bound,flush=True)
        gc.collect()
    (E145/'raw.json').write_text(json.dumps(out,sort_keys=True))
if __name__=='__main__':run()
