from pair import *
from grid import matching
import json
from pathlib import Path
def idx(s):
    return [i for i in range(6) if s>>i&1]
rows=(5,5,6,9,10,10)
def state(u,a,m):
    required=union(rows[i] for i in idx(a))&~m
    def entry(r):
        edges=sorted((r[rows[i]&~m],i) for i in idx(u))
        return ((r[required],tuple(x for x,i in edges)),[i for x,i in edges],r)
    return min(map(entry,P))
def simulate(w,send,table):
    a=[0,0];u=[63,63];m=[0,0]
    tape=[]
    while w:
        C['replay']+=1
        assert C['replay']<=100000
        H=[state(u[i],a[i],m[i]) for i in range(2)]
        order=sorted(range(2),key=lambda i:H[i][0])
        key=(*[H[i][0] for i in order],w)
        j,*acts=choices[key]
        table[str(key)]=choices[key]
        assert not w[0] or j==w[0]
        q=[]
        for i,(f,b) in zip(order,acts,strict=True):
            h,T,r=H[i]
            assert f<1<<len(T) and not b&~(h[0]&j)
            for k in idx(f):
                assert u[i]>>T[k]&1
                u[i]^=1<<T[k]
                q.append(6*i+T[k])
            for x in [1,2,4,8]:
                if r[b]&x:
                    assert j&x and not m[i]&x
                    q.append(6*i+next(k for k in idx(a[i]) if rows[k]&x))
        assert len(set(q))==len(q)
        if q:
            live=send(j,q)
            for i in live:
                g,k=divmod(i,6)
                a[g]|=1<<k
                m[g]|=j&rows[k]
            tape.append((j,q))
        w=w[1:]
    assert u==[0,0]
    for i in range(2):assert m[i]==union(rows[k] for k in idx(a[i]))
    return sum(len(q) for j,q in tape)-12,len(tape)
if __name__=='__main__':
    hist=Counter();dist=Counter();pairs=[]
    for name,w in [('fixed',(3,12)*3),('adaptive',(0,)*6)]:
        target=pair(root,root,w)
        totals=[]
        table={}
        for case in range(4096):
            def send(j,q):return [i for i in q if case>>i&1]
            z=simulate(w,send,table)
            live=[rows[i%6]<<(4*(i//6)) for i in range(12) if case>>i&1]
            lower=union(live).bit_count()-len(matching(live))
            assert z[0]>=lower
            dist[name,z[0]-lower]+=1
            totals.append(z)
        assert tuple(map(sum,zip(*totals)))==target
        pairs.append(totals)
        raw=json.dumps(table,sort_keys=True,separators=(',',':'))+'\n'
        Path(__file__).with_name(name+'.json').write_text(raw)
        print(name,target,len(table),len(raw),C,flush=True)
    for f,a in zip(*pairs):
        hist[f[0]-a[0]]+=1
    print('savings',hist,'overhead',dist)

