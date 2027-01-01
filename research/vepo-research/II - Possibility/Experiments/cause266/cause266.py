from enable265 import *
from copy import deepcopy
def check(Q,A,x,y,w):
    assert inside(x,Q)and inside(y,Q)
    def validq(z):
        return inside(z,Q)and all(T[z[i]]>>z[j]&1 for i,row in enumerate(A)for j,T in row.items())
    assert validq(x)and validq(y)
    parts=sorted(partition(Q,A,w),key=lambda a:not inside(x,a))
    assert len(parts)==2 and inside(x,parts[0])and inside(y,parts[1])
    L,R=parts
    forced=[i for i in range(len(Q))if not L[i]&R[i]]
    if len(forced)>3:return False,forced
    d,n,get=distance(L,R,A,w)
    if d>3:return False,forced
    a,b=get(0)
    trip=walk(x,a,L,A,w)+walk(b,y,R,A,w)
    assert all(validq(z) for z in trip)
    assert trip[0]==x and trip[-1]==y and max(hamming(p,q)for p,q in zip(trip,trip[1:]))<=3
    w.charge('stages',len(trip))
    return True,trip

def run266(label,raw,base,addition,w):
    D,decl,uses=raw
    M=sum(1<<j for j in base)
    F=M|1<<addition
    S,A,u,t=derive(raw,M,M,w)
    Q,H,U,T=derive(raw,F,F if label=='A'else M,w)
    x,y=[tuple(next(a for a in indices(m)if row[a]==row[j])for row,m in zip(D,S))for j in (min(base),max(base))]
    if label=='A':
        # Keep the base representatives when added versions merely alias them.
        opts=[i for i,row in enumerate(D)if row[addition]not in {row[j]for j in base}]
        def instance(chosen):
            return tuple(m|(1<<addition if i in chosen else 0)for i,m in enumerate(S)),H
    else:
        assert S==Q
        def table(G,i,j):
            return G[i].get(j,[65535]*16)
        opts=[]
        for i,j in combinations(range(len(S)),2):
            if j not in A[i] and j not in H[i]:continue
            a,b=table(A,i,j),table(H,i,j)
            assert not any(a[k]&~b[k]&S[j]for k in indices(S[i]))
            cells=[(k,c)for k in indices(S[i])for c in indices(S[j]&b[k]&~a[k])]
            if cells:
                opts.append((i,j))
                print('cells',i,j,cells)
        def instance(chosen):
            B=[row.copy()for row in A]
            for i,j in chosen:
                B[i][j]=table(H,i,j)
                B[j][i]=table(H,j,i)
            return S,B
    print('options',label,opts,flush=True)
    memo={}
    def solve(q):
        chosen=tuple(opt for opt,status in zip(opts,q)if status)
        if chosen not in memo:
            curr,rel=instance(chosen)
            memo[chosen]=check(curr,rel,x,y,w)
            print('result',chosen,memo[chosen][0],len(memo[chosen][1]),flush=True)
        return memo[chosen][0]
    P,N=frontier(len(opts),solve,w)
    print('front',label,len(memo),P,N,w)
    for q in P:
        chosen=tuple(opt for opt,status in zip(opts,q)if status)
        z,trip=memo[chosen]
        assert z and all(valid(v,U,T)for v in trip)
        print('min',label,chosen,len(trip))
        print('witness',json.dumps(trip))
        if label=='A':
            for i in chosen:
                print('path',i,len(D[i][addition]),sum(v[i]==addition for v in trip))
        else:
            hits=Counter()
            for v in trip:
                chosen_masks={name:union(m for (i,line),m in sites.items()if m>>v[i]&1)for name,sites in u.items()}
                for key,m in t.items():
                    name,i,line=key
                    if m>>v[i]&1 and not chosen_masks[name]&m:
                        reason='ambiguous'if name not in U else 'exempt'if key not in T else 'signature'
                        hits[reason,i,name.decode(),line.strip().decode(errors='replace')]+=1
            print('hits',len(hits),list(hits.items())[:15])
if __name__=='__main__':
    root=Path(__file__).parent.parent
    hist=(root/'midpoint174'/'history.txt').read_text().splitlines()
    data={};groups=[]
    for runname,folder in zip(['transfer139','midpoint174'],sys.argv[1:],strict=True):
        ix=json.loads((root/runname/'sources.json').read_bytes())
        groups.append(set(ix))
        for ref in ix:data[ref]=fetch(ix,folder,ref)
    refs=sorted(data,key=hist.index,reverse=True)
    w=Work()
    raw=scan_once([data[r]for r in refs],w)
    print('scan',w)
    for label,G,offset in zip('AB',groups,[136,145]):
        ix=[i for i,r in enumerate(refs)if r in G]
        run266(label,raw,ix,refs.index(hist[offset]),Work())
