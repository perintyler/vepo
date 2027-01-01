from cert219 import *
for t,n,g,R,C in fixtures():
    if t not in ('604','513'):continue
    w=Work()
    B=prepare(g,[r[:4]for r in R],n,w)[0]
    T=varying(R,B)
    labels=sorted({p for r in T for p in r[:2]if p})
    for i,x in enumerate(B):
        for j,y in enumerate(B[:i]):
            wts=Counter()
            for a,b,c,z in T:
                wts[b if x&z else a]+=c
                wts[b if y&z else a]-=c
            print(t,i,j,[(labels.index(z),v,z.bit_count())for z,v in wts.items()if z and v])
