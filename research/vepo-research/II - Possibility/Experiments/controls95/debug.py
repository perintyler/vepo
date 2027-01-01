from ctrl import *
d,g,r,p,H,E,F=load()
w=Counter()
controls=[15,23,77,95]
U,live,project=reach(d,g,r,controls,sum(map(bit,defaults))&H,w)
seen=set()
for i,x in enumerate(E):
    if x.bit_count()<3:continue
    for j in range(16):
        f=sum(b for b,y in live.items() if not y[i]>>j&1)
        raw=sum(b for b,v in p[i].items() if project(v,False)>>j&1)
        if f.bit_count()>=raw.bit_count():continue
        fixed=bool(f&bit(79))
        left=sum(b for b,v in p[i].items() if project(v,fixed)>>j&1)
        if left.bit_count()>(f&~bit(79)).bit_count():
            state=labels(left),labels(f),j
            if state not in seen:
                seen.add(state)
                print(i,r[i][0],labels(raw),labels(left),labels(f),[x for k,x in enumerate(controls) if j>>k&1])
