from itertools import permutations,combinations
from pathlib import Path

source=(Path(__file__).resolve().parents[1]/'F241-stack/stack.py').read_text()
exec(source[source.index('def step'):source.index('def verify')])
cost=0
def tick():
    global cost
    assert cost<550000
    cost+=1

def result(order,zeros):
    for i,v in enumerate(order):
        if v in zeros:return v,i+1
    return None,len(order)

for n in range(1,7):
    full=(1<<(n-1))-1
    for mask in range(1<<n):
        zeros={i for i in range(n) if not mask>>i&1}
        for k in range(n+1):
            for w in permutations(range(n),k):
                tick()
                s=(full,mask>>1,mask&1)
                out=None
                for v in w:
                    if v: s,_=step(s,v-1)
                    s,z=step(s,'S')
                    assert z==2
                    s,z=step(s,'F')
                    if z==1:
                        out=v
                        break
                assert out==result(w,zeros)[0]
print('stack',cost)
for n in (4,5,6):
    universe=range(n)
    orders=list(permutations(universe))
    def tab(k):
        return [tuple(result(w,z)[0] for z in combinations(universe,k)) for w in orders]
    tri,quad=tab(3),tab(4)
    exact=strong=0
    for i,j in combinations(range(1,len(orders)),2):
        tick()
        codes=list(zip(tri[0],tri[i],tri[j]))
        ok=len(set(codes))==len(codes)
        assert ok==all(len(set(a))==3 for a in zip(quad[0],quad[i],quad[j]))
        exact+=ok
        strong+=all(len(set(a))==3 for a in codes)
    print('permutations',n,exact,strong)
for n in (8,16,32):
    direct=[(x,) for x in range(n)]
    lex=[sorted(range(n),key=lambda x:x^u) for u in range(n)]
    for i in range(n-1,-1,-1):
        candidate=lex[:i]+lex[i+1:]
        tick()
        if all(len({result(w,z)[0] for w in candidate})==3 for z in combinations(range(n),3)):
            lex=candidate
    for rows in (direct,lex):
        worst=0
        for z in combinations(range(n),3):
            tick()
            labels,prices=zip(*(result(w,z) for w in rows))
            assert set(labels)-{None}==set(z)
            worst=max(worst,sum(prices))
        print('design',n,len(rows),sum(map(len,rows)),worst)
print('checks',cost)
