from image871 import *
from route_components import Route
from route_address import select
from functools import cache
E=Path(__file__).parent

def predecessor(dd,root,target,bits,w):
    @cache
    def best(node):
        w.charge('previous',1)
        if node<2:return (0,0) if node else None
        j,a,b=dd.nodes[node]
        i=dd.ids[j]
        if i not in target:return best(a)
        if i not in bits:return best(b)
        low,high=best(a),best(b)
        if low is None:return high
        low=low[0]+dd.cost[j],low[1]|(1<<j)
        return min(low,high) if high is not None else low
    cost,mask=best(root)
    best.cache_clear()
    return cost,{v for j,v in enumerate(dd.ids) if mask>>j&1}

def trace(dd,S,block,target,k,w):
    cur=set(target)&set(dd.ids)
    last=next(j for j,f in enumerate(S) if dd.match(f,cur))
    result=[]
    for j in range(last-1,-1,-1):
        cost,m=predecessor(dd,S[j],cur,block,w)
        assert m and m<=cur&block and 0<cost<=k
        result.append(m)
        cur-=m
        assert dd.match(S[j],cur) and (not j or not dd.match(S[j-1],cur))
    assert not cur&block
    return result[::-1]

class Symbolic(Route):
    def __init__(self,A,C,H,cap,groups,rules,W,pins,w):
        self.start,self.end,self.hard,self.cap=A,C,H,cap
        self.groups,self.weights=groups,W
        self.cuts=translate(groups,C,compile_rows(groups,rules,W,cap,w))
        self.rows=H|pins|self.cuts
        self.blocks=[(g,contexts(g,rules,w) if sum(W[i] for i in g)>cap else None)
                     for g in components(W,rules,w)]
        assert valid(A,self.rows) and valid(C,self.rows)
    def leg(self,block,local,target,work):
        if local is None or not block&target:return super().leg(block,local,target,work)
        dd,S,_=build(sorted(block),local,self.weights,self.cap,work)
        return trace(dd,S,block,target,self.cap,work)

def panel():
    prior={r['key']:r for r in map(json.loads,(E.parent/'image871/main.log').read_text().splitlines())}
    for row,A,C,H,K,cap,G,rules,W,pins,w in inputs():
        route=Symbolic(A,C,H,cap,G,rules,W,pins,w)
        assert sorted(route.cuts)==list(map(tuple,prior[row['key']]['cuts']))
        yield row,route,K,w

if __name__=='__main__':
    for row,route,K,w in panel():
        A,C=route.start,route.end
        d=sum(A[i]!=C[i] for i in A)
        r=dict(key=row['key'],work=w,distance=d,peak=route.cap,stage='select')
        try:
            mid=select(A,C,route.rows,K,d//2,(d+1)//2,None,r)
            if mid is None:r['stage']='empty'
            else:
                if 'result' in row:
                    for t in ('volume','active','target','lo','hi','rank'):assert r[t]==row['result'][t]
                r['stage']='expand'
                steps,split=route.expand(mid,w)
                r.update(steps=steps,split=split,selected=sorted(i for i in mid if mid[i]),stage='done')
        except OverflowError as exc:r['unknown']=str(exc)
        print(json.dumps(r,sort_keys=True),flush=True)
