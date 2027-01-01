from collections import Counter
from bounded import Stop
from circuit import support

def changed(m,n,a,vars,pairs):
    index={v:i for i,v in enumerate(sorted(support(pairs)))}
    assert len(index)<=6
    origin={m.level[vars[v][0]]:i for v,i in index.items()}
    nextkey={v:k for k,v in origin.items()}
    assert all(len(vars[v])==1 for v in index)
    edges=[(index[-x],index[y]) for x,y in pairs]
    level=Counter({(a[1],(None,)*len(index)):1<<(n-len(m.level))})
    altered=steps=peak=stored=0
    for k in range(len(m.level)):
        out=Counter()
        for (node,marks),cnt in level.items():
            lo,hi=m.expand(k,node)
            for option,(val,child) in enumerate((lo,hi)):
                if m.calls>=2000000: raise Stop('product')
                m.calls+=1
                steps+=1
                values=list(marks)
                if k in origin:
                    values[origin[k]]=False if option==0 else (0,node)
                for j,v in enumerate(values):
                    if not isinstance(v,tuple): continue
                    diff,other=v
                    if k==nextkey.get(j): pick=0
                    else: pick=option
                    off,target=m.expand(k,other)[pick]
                    gap=diff+val-off
                    if child==target:
                        assert 0<=gap<=2
                        values[j]=gap>0
                    elif gap+m.bounds[child][0]>m.bounds[target][1]:
                        values[j]=True
                    elif gap+m.bounds[child][1]<=m.bounds[target][0]:
                        values[j]=False
                    else: values[j]=(gap,target)
                if any(values[x] is True and values[y] is False for x,y in edges):
                    altered+=cnt<<(len(m.level)-1-k)
                elif not all(isinstance(v,bool) for v in values):
                    key=child,tuple(values)
                    if key not in out:
                        if len(out)>=100000: raise Stop('profiles')
                        if (len(level)+len(out)+1)*(2+len(values))>1000000: raise Stop('storage')
                        stored+=1
                    out[key]+=cnt
        level=out
        peak=max(peak,len(level))
    assert not level
    print('membership product',steps,stored,peak,altered)
    return altered
