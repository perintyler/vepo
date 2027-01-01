from pathlib import Path
p=Path(__file__).parent
s=(p/'simul.py').read_text().replace('from pat import *','''from pat import *
budget=7900000
def direct(x,r,g,m):
    global budget
    reached={r}
    q=[r]
    mask=0
    while q:
        u=q.pop()
        mask|=m[u]
        budget-=len(g[u])
        if budget<0:raise OverflowError
        for v,t in g[u]:
            if v not in reached and (not t or bool(x>>(abs(t)-1)&1)==(t>0)):
                reached.add(v)
                q.append(v)
    return mask''')
s=s.replace('union|=direct(y,i,g,m)&~direct(y,r,g,m)','union|=sum(j for j,v in row.items() if d.value(y,[v]))')
s=s.replace("    print(dist)","    print('direct visits',7900000-budget,file=sys.stderr)\n    print(dist)")
(p/'bounded.py').write_text(s)
