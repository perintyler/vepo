from itertools import product
from collections import Counter
units=0
def tick(n=1):
    global units
    units+=n
    if units>800000:raise RuntimeError((units,len(states)))
states=[(x,tuple(j.bit_count() for j in range(8))) for x in product('ABC',repeat=3)]
idx={s:i for i,s in enumerate(states)}
arcs=[]
inf=100
for x,b in states:
    row=[]
    for a in 'ABC':
        diff=(x[0]!='A')*8+(x[1]!='B')*4+(a!='C')
        table=[inf]*8
        for mask in range(16):
            tick()
            if mask&diff or (not diff and mask&13==13):
                k=mask&7
                table[k]=min(table[k],b[mask>>1]+(mask&1))
        low=min(table)
        assert 0<=low<=4
        y=tuple(t-low if t<inf else inf for t in table)
        assert max(v for v in y if v!=inf)<=3
        s=(x[1:]+(a,),y)
        if s not in idx:
            idx[s]=len(states)
            states.append(s)
        row.append((idx[s],low,a))
    arcs.append(row)
print('states',len(states),'costs',Counter(c for row in arcs for j,c,a in row))
p=[0]*len(states)
for k in range(1,100):
    tick(len(states)*3)
    q=[max([0]+[p[j]+4*c-3 for j,c,a in row]) for row in arcs]
    if k<=5:print('step',k,max(q),max(q[:27]))
    if p==q:
        print('proved',k,'initial excess',max(p[:27]),'range',min(p),max(p))
        break
    p=q
else:print('no certificate',max(p[:27]))
print('units',units)
