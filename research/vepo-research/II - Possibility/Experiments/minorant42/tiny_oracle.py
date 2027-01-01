def distance(seq,t,events):
    events['vectors']+=1
    events['cells']+=len(t)*len(seq)
    assert events['vectors']<=16000 and events['cells']<=3000000
    r=list(range(len(t)+1))
    for c in seq:
        w=[r[0]+1]
        for i,x in enumerate(t):
            w.append(min(w[-1]+1,r[i+1]+1,r[i]+2*(x!=c)))
        r=w
    return r[-1]
