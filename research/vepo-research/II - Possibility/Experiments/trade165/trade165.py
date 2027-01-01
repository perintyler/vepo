from oracle164 import *
from pathlib import Path
D=Path(__file__).parent
def merge(points,w):
    d={}
    for h,v,s in points:
        if h not in d or v>d[h][0]:d[h]=v,s
    out=[]
    for h,(v,s) in sorted(d.items(),reverse=True):
        if not out or v>out[-1][1]:out.append((h,v,s))
    w.charge('labels',len(out),1000000)
    return out
def frontier(G,cubes,gains,base,w):
    _,rewards=normalize(G,cubes)
    nodes={uv:(h,0) for uv,h in rewards.items()}
    for j in bits(G.universe):
        k=G.units[j.bit_length()-1]
        gain=sum(gains[b.bit_length()-1] for b in bits(k))
        if not gain:continue
        key=(j|G.pred[j],0) if gain>0 else (0,j|G.succ[j])
        h,v=nodes.get(key,(0,0))
        nodes[key]=h,v+abs(gain)
        if gain<0:base-=gain
    terms=list(nodes)
    m=len(nodes)
    graph={}
    for i,(a,b) in enumerate(nodes):
        w.charge('pairs',m)
        graph[1<<i]=sum(1<<j for j,(u,v) in enumerate(terms) if a&v or b&u)
    w.update(nodes=m,edges=sum(x.bit_count() for x in graph.values())//2)
    @cache
    def solve(S):
        w.charge('states',1,200000)
        if not S:return [(0,0,0)]
        w.charge('visits',S.bit_count())
        j=max(bits(S),key=lambda k:(graph[k]&S).bit_count())
        comp=todo=j
        while todo:
            k=todo&-todo
            nxt=graph[k]&S&~comp
            todo=(todo^k)|nxt
            comp|=nxt
        if comp!=S:
            A,B=solve(comp),solve(S^comp)
            w.charge('products',len(A)*len(B))
            return merge(((h+t,v+u,s|x) for h,v,s in A for t,u,x in B),w)
        key=terms[j.bit_length()-1]
        h,v=nodes[key]
        yes=solve(S&~(graph[j]|j))
        take=[(h+t,v+u,key[0]|x) for t,u,x in yes]
        return merge(take+(solve(S^j) if graph[j]&S else []),w)
    try:
        ans=[]
        for h,v,s in solve((1<<m)-1):
            mask=sum(G.units[i.bit_length()-1] for i in bits(s))
            assert count(cubes,mask)==h
            assert all(not mask>>(-a-1)&1 or mask>>(b-1)&1 for a,b in G.rules)
            ans.append((h,base-v,mask))
        return ans
    finally:solve.cache_clear()
def run():
    for t,G,cubes,gains,base in read():
        w=Work()
        result=frontier(G,cubes,gains,base,w)
        assert all(base-sum(gains[j.bit_length()-1] for j in bits(x))==v for h,v,x in result)
        print(t,dict(w),len(result),result[0],result[-1],[(h,v) for h,v,_ in result[:8]],flush=True)
        print('points',t,json.dumps(result,separators=(',',':')))
if __name__=='__main__':run()
