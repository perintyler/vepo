from bounded import *
from joint import histogram
from graphlib import TopologicalSorter
def solve_reduced(n,r,e,mode,stats=True):
    grouped=affected(r,e)
    edges=tuple(c for cc in grouped for c in cc)
    base=tuple(sorted(set(r)&set(edges)))
    mask=support(e)
    r,e,m=simplify(base,e,support(edges))
    reduced=tuple(sorted(set(r+e)))
    if not reduced: return Counter({0:1<<n})
    seq=[x for x,_ in order(reduced,mode.replace('rev',''))]
    if mode.startswith('rev'): seq.reverse()
    pos={}
    for x in seq:
        pos[x]=list(range(1+sum(map(len,pos.values())),1+m[x]+sum(map(len,pos.values()))))
    manager=Manager([i for x in seq for i in pos[x]])
    a,b=None,None
    def single(f):
        c=Circuit()
        root=c.compile(f)
        root=c.product([root]+[c.both(i) for i in seq if i not in support(f)])
        val={1:(0,0)}
        for k,(op,i,j) in enumerate(c.nodes[2:],2):
            if op=='lit':
                val[k]=(0,0)
                if i>0:
                    for v in pos[i]:
                        val[k]=manager.apply('+',val[k],manager.node(manager.level[v],(-13-int(i in mask),0),(13-int(i in mask),0)))
            else: val[k]=manager.apply('+' if op=='*' else 'max',val[i],val[j])
        return val[root]
    try:
        a=single(r)
        b=single(reduced)
        result=histogram(manager,n,a,b)
        if stats: print('ok',mode,len(manager.nodes),len(manager.memo),manager.calls)
        return result
    except Stop as ex:
        print(mode,a,b,'stopped',ex,len(manager.nodes),len(manager.memo),manager.calls)
if __name__=='__main__':
    n,r,e=source(sys.argv[1])
    for mode in ('degree','fill','revdegree','revfill'):
        res=solve_reduced(n,r,e,mode)
        if res: summary(res,n)
