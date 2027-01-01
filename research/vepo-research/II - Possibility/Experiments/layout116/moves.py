from layout import *
from itertools import accumulate
from operator import xor

def improve(t,path):
    f=t.f
    z=list(map(f.cost,path))
    t.use('incidence',len(z)*(len(f.old)+len(f.new)))
    val=(max(z),sum(z))
    left=list(accumulate(z,max))
    right=list(accumulate(z[::-1],max))[::-1]
    up=[t.delta(x,False) for x in path]
    down=[t.delta(t.U^x,True) for x in path]
    seq=[x^y for x,y in zip(path,path[1:])]
    found=None
    for i,b in enumerate(seq):
        for step in (1,-1):
            hi=0
            total=sum(z)
            for j in (range(i+1,len(seq)) if step==1 else range(i-1,-1,-1)):
                t.use('moves',1,40000000)
                if step==1:
                    total-=z[j]
                    v=z[j+1]+down[j+1][b]
                else:
                    total-=z[j+1]
                    v=z[j]+up[j][b]
                total+=v
                hi=max(hi,v)
                pair=max(hi,left[min(i,j)],right[max(i,j)+1]),total
                if pair<val:
                    val=pair
                    found=i,j
    if not found:return None
    out=seq.copy()
    i,j=found
    out.insert(j,out.pop(i))
    chosen=list(accumulate(out,xor,initial=0))
    test=list(map(f.cost,chosen))
    assert val==(max(test),sum(test))
    return chosen

if __name__=='__main__':
    for tag in tags:
        f=Family(tag)
        t=Layout(f)
        path=t.bridge(t.U)
        peaks=[]
        for _ in range(8):
            peaks.append(t.evaluate(path))
            updated=improve(t,path)
            if not updated:break
            path=updated
        peaks.append(t.evaluate(path))
        print(tag,peaks,sum(map(f.cost,path)),t.w,flush=True)
