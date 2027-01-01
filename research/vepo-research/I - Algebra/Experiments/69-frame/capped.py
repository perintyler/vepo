from frame import frame_binary, _windows
from binary_normal import normalize_binary
from itertools import combinations_with_replacement,product
from collections import Counter

def key(words):
    return bytes(sorted(int('1'+s,2) for s in words))

def decode(plan):
    return key(''.join(''.join(w) for w in row) for row in product(*plan))

def costs(plan, h, t):
    return sum(h if len(g)==1 else 2 for g in plan)+sum(1+(t-1)*(x=='1') for g in plan for w in g for x in w)

# Alternative oracle uses a cut graph on all tape points.
def hit(norm,h,t):
    n=norm.count(((),()))
    tape,cores,L,R=_windows(norm[n:],Counter())
    weights=[0]
    for x in tape:
        weights.append(weights[-1]+(t if x=='1' else 1))
    base=costs(norm,0,t)
    if not cores and not n:
        return base+h*bool(tape)
    dist=[0]
    for j in range(1,len(tape)+1):
        dist.append(min(dist[i]+min(h,weights[j]-weights[i]) for i in range(j)
                        if not any(i<a<=b<j for a,b in zip(L,R))))
    return base+dist[-1]

cases=((1,1),(3,1),(7,3))
table={}
caps={}
words=[''.join(w) for d in range(6) for w in product('01',repeat=d)]
menus=[[] for d in range(6)]
for g in [(w,) for w in words]+list(combinations_with_replacement(words,2)):
    if max(map(len,g))>0:
        menus[max(map(len,g))].append((g,tuple(costs([g],h,t) for h,t in cases)))
count=Counter()
def visit(stages,obs,values,budget,bins):
    for extra in range(6-bins):
        k=key(obs*(2**extra))
        cost=[x+extra*2 for x in values]
        if k not in table:
            table[k]=([('', '')]*extra+stages,cost)
        else:
            best=table[k][1]
            for i,x in enumerate(cost):
                best[i]=min(best[i],x)
        z=sum(len(g)==1 for g in stages)
        cell=caps.setdefault(k,[100]*6)
        cell[z]=min(cell[z],cost[0]-2*(bins+extra)-z)
        count['plans']+=1
        assert count['plans']<=2000000
    for d in range(1,budget+1):
        for g,c in menus[d]:
            visit(stages+[g],[x+y for x in obs for y in g],[x+y for x,y in zip(values,c)],budget-d,bins+len(g)-1)

visit([],[''],[0]*len(cases),5,0)
print('classes',len(table),count,flush=True)
for k,(plan,opt) in table.items():
    norm=normalize_binary(plan)
    n=norm.count(((),()))
    tape,cores,L,R=_windows(norm[n:],Counter())
    baseline=sum(len(w) for g in norm for w in g)
    dist=[0]+[100]*len(L)
    for cap in range(6):
        dist=[0]+[min(dist[i]+max(0,L[j]-R[i]) for i in range(j+1)) for j in range(len(L))]
        value=baseline+dist[-1]
        if not cores and not n and tape and not cap:
            value=100
        best=min(caps[k][:cap+1])
        assert value==best,(plan,value,cap,caps[k],L,R)
        count['caps']+=1
print(count)
