from collections import Counter
def allocate(offers,E,Q,w):
    # options per path (excess ceiling, free count, total usable count)
    # For each exact sum of quoted ceilings store optimum at MOST q paid.
    layer={0:[(1,())]*(Q+1)}
    for p,opts in offers.items():
        if opts==[(0,1,1)]: continue
        out={}
        for i,prior in layer.items():
            for c,f,n in opts:
                e=i+c
                if e>E or n==0: continue
                line=out.setdefault(e,[(0,None)]*(Q+1))
                def update(lo,hi,L,R):
                    if lo>hi: return
                    q=(lo+hi)//2
                    best=0
                    pos=L
                    end=min(R,q)
                    w['comparisons']+=max(0,end-L+1)
                    assert w['comparisons']<=20000000
                    for j in range(L,end+1):
                        v=prior[j][0]*min(n,f+q-j)
                        if v>best:
                            best=v
                            pos=j
                    if best>line[q][0]:
                        line[q]=best,prior[pos][1]+((p,c,f,min(n-f,q-pos)),)
                    w['updates']+=1
                    assert w['updates']<=5000000
                    update(lo,q-1,L,pos)
                    update(q+1,hi,pos,R)
                update(0,Q,0,Q)
        layer={e:row for e,row in out.items() if row[-1][0]}
        w['retained']+=len(layer)*(Q+1)
        assert w['retained']<=300000
    return [max(((row[q][0],-e,row[q][1]) for e,row in layer.items()),default=(0,0,None)) for q in range(Q+1)]
