from joint import load,roster
from collections import Counter
Q=82
E=20
V=10**12
data=load()
paths=roster(data)
rows=[data[p] for p in paths]
assert len(rows)==len(set(paths))==len(data)
w=Counter()
suf=[[[1]*(Q+1) for e in range(E+1)]]
for menu in reversed(rows):
    prev=suf[-1]
    table=[[0]*(Q+1) for e in range(E+1)]
    for r in range(Q+1):
        last=0
        for c,f,n in menu:
            if n<r or f+r<=last: continue
            last=f+r
            w['scalar']+=(E+1-c)*(Q+1-r)
            assert w['scalar']<=70000000
            for e in range(c,E+1):
                a,b=table[e],prev[e-c]
                for q in range(r,Q+1):
                    if b[q-r]*last>a[q]: a[q]=b[q-r]*last
    suf.append(table)
suf.reverse()
def advance(i,x,a,j):
    z=[0]*(E+1)
    w['fronts']+=1
    assert w['fronts']<=300000
    last=0
    for c,f,n in rows[i]:
        size=f+max(0,min(x,n)-j)
        if size<=last: continue
        last=size
        w['probes']+=E+1-c
        assert w['probes']<=8000000
        for e in range(c,E+1):
            z[e]=max(z[e],size*a[e-c])
    return z
def refute(prefix,remaining,states):
    i=len(prefix)
    assert i<len(rows),prefix
    w['prefixes']+=1
    for k in range(min(remaining,rows[i][-1][2])+1):
        nxt=[]
        for lost,a in states:
            for j in range(min(2-lost,k),-1,-1):
                future=max(0,remaining-k-(2-lost-j))
                z=advance(i,k,a,j)
                if all(z[e]*suf[i+1][E-e][future]<V for e in range(E+1)):
                    w['refutations']+=1
                    break
                nxt.append((lost+j,z))
            else: continue
            break
        else:
            refute(prefix+[k],remaining-k,nxt)
try: refute([],Q,[(0,[1]*(E+1))])
finally: print(w)
print('infeasible',Q)
