from cut270 import *

def blocks(src,dst,lo,hi):
    if src==0 or (src or 0)&lo:return False
    if dst==0:return True
    return bool((dst or 0)&hi&~(src or 0))

def contract(S,cells,lo,hi,w):
    adj=[{}for i in S]
    for (i,j),T in cells.items():
        adj[i][j]=T
        adj[j][i]={(b,a):m for (a,b),m in T.items()}
    D=list(S)
    queue=set(range(len(S)))
    log=[]
    def can(i,a,b):
        for j,T in adj[i].items():
            for c in indices(D[j]):
                w.charge('test',1)
                if blocks(T.get((a,c)),T.get((b,c)),lo,hi):return False
        return True
    while queue:
        i=min(queue)
        queue.remove(i)
        for a in list(indices(D[i])):
            for b in indices(D[i]^(1<<a)):
                w.charge('tries',1)
                if can(i,a,b):
                    D[i]^=1<<a
                    queue.update(adj[i])
                    log.append((i,a,b))
                    break
    return tuple(D),log

def models(raw,w):
    S,A,cells,keys,defs=explain(raw,w)
    names=sorted(set(k[0]for k in keys))
    for byname in (True,False):
        f=names if byname else keys
        Z={(i,j):{ab:union(1<<names.index(keys[h][0])for h in indices(m))for ab,m in T.items()}for (i,j),T in cells.items()}if byname else cells
        minimal=set()
        for (i,j),T in sorted(Z.items()):
            for p in sorted(splits(S[i],S[j],T,w)):admit(minimal,p,w)
        yield S,Z,f,sorted(minimal),sorted(hit(minimal,w))
def active(x,cells,mask):
    for (i,j),T in cells.items():
        p=T.get((x[i],x[j]))
        if p==0 or (p or 0)&mask:return False
    return True
def residual(Q):
    return {i:m.bit_count()for i,m in enumerate(Q)if m.bit_count()>1}
if __name__=='__main__':
    for label,raw,paths,w in observe(sys.argv[1:]):
        for S,Z,f,mins,drop in models(raw,w):
            print('features',len(f),'min',len(mins),'boxes',len(drop))
            full=(1<<len(f))-1
            for off in drop:
                M=full^off
                for lo in [0,M]:
                    Q,log=contract(S,Z,lo,M,w)
                    if not residual(Q):
                        assert active([a.bit_length()-1 for a in Q],Z,M)
                    print('max' if lo else 'all','drop',list(indices(off)),len(log),residual(Q))
                    if not residual(Q):break
        print('work',w,flush=True)
