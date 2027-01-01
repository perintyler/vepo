from collections import Counter
from pathlib import Path
import json
V=10**12
def load():
    return {p:[(c,f,n-f) for c,f,n in row] for p,row in json.loads(Path('offers.json').read_bytes()).items() if row!=[[0,1,1]]}
def limit(w,key,n,bound):
    w[key]+=n
    if w[key]>bound: raise OverflowError(key)
def grow(prev,menu,loss,Q,w):
    E=len(prev)-1
    layer=[None]*(E+1)
    last=None
    for c,f,r in menu:
        n=min(max(0,r-loss),Q)+f
        if last is not None and last[0]>=f and last[1]>=n: continue
        last=(f,n)
        for e in range(c,E+1):
            prior=prev[e-c]
            if n==f:
                row=[f*v for v in prior]
                limit(w,'updates',Q+1,25000000)
            else:
                row=[0]*(Q+1)
                # Charge only passing keys. Every deletion counts against total
                # budget separately when support sizes are measured.
                def update(a,b,L,R):
                    if a>b: return
                    mid=(a+b)//2
                    value,pos=-1,L
                    end=min(mid,R)
                    limit(w,'pairs',end-L+1,90000000)
                    for j in range(L,end+1):
                        z=prior[j]*min(n,f+mid-j)
                        if z>value: value,pos=z,j
                    row[mid]=value
                    update(a,mid-1,L,pos)
                    update(mid+1,b,pos,R)
                update(0,Q,0,Q)
                limit(w,'updates',Q+1,25000000)
            old=layer[e]
            if old is not None: row=list(map(max,old,row))
            layer[e]=row
    return layer
def suffix(rows,E,Q,w):
    out=[[[1]*(Q+1) for _ in range(E+1)]]
    for row in rows[::-1]: out.append(grow(out[-1],row,0,Q,w))
    assert len(out)*(E+1)*(Q+1)<=800000
    return out[::-1]
if __name__=='__main__':
    import itertools
    data=load()
    favs=['git/src/lib','hunk_lift','lifecycle_chaos','vfs_server','json_lift','cli/src/mount','warm_target','project/src/lib']
    order=[next(p for p in data if x+'.rs' in p) for x in favs]
    order+=sorted(set(data)-set(order))
    rows=[data[p] for p in order]
    w=Counter()
    suf=suffix(rows,20,92,w)
    for i,j in itertools.combinations_with_replacement(range(6),2):
        a=suf[j+1]
        for p in reversed(range(j+1)): a=grow(a,rows[p],int(p==i)+int(p==j),92,w)
        # A valid lower bound takes min surviving charge after failure plus two.
        print(i,j,next((q for q,v in enumerate(a[20]) if v>=V),None),a[20][90],flush=True)
    print(w)
