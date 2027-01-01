from itertools import combinations,product
from functools import cache
units=0
def charge():
    global units
    assert units+1<=750000
    units+=1

def run(abc):
    used=[0]*3
    def take(g):
        used[g]+=1
        return 3*g+used[g]-1
    queries=[(i,) for i in range(9)]
    for mult,(u,v) in zip(abc,((0,1),(1,2),(0,2))):
        for _ in range(mult):
            queries.append((take(u),take(v)))
    states=[sum(1<<(3*i+a) for i,a in enumerate(trit)) for trit in product(range(3),repeat=3)]
    universe=(1<<27)-1
    masks=[sum(((s&sum(1<<i for i in q)).bit_count()%2)<<j for j,s in enumerate(states)) for q in queries]
    @cache
    def solve(s,d,r):
        charge()
        if s.bit_count()<=1:return ()
        if r<=0 or s.bit_count()>1<<d:return None
        # Every member of a batch can be treated as its first question.
        qs=[j for j,q in enumerate(masks) if 0<(s&q).bit_count()<s.bit_count()
            and max((s&q).bit_count(),(s&~q).bit_count())<=1<<(d-1)]
        for k in range(min(d,len(qs)),0,-1):
            if r==1 and k<(s.bit_count()-1).bit_length():break
            for ask in combinations(qs,k):
                charge()
                parts={0:s}
                for j in ask:
                    parts={2*y+b:w for y,x in parts.items() for b,w in enumerate((x&~masks[j],x&masks[j])) if w}
                if any(x.bit_count()>1<<(d-k) for x in parts.values()):continue
                children={}
                for y,x in sorted(parts.items(),key=lambda p:-p[1].bit_count()):
                    child=solve(x,d-k,r-1)
                    if child is None:break
                    children[y]=child
                else:return (ask,children)
        return None
    for r in range(1,6):
        sol=solve(universe,5,r)
        if sol is not None:
            transcripts=set()
            for s in states:
                tree=sol
                record=[]
                count=0
                while tree:
                    ask,kids=tree
                    count+=len(ask)
                    y=0
                    for j in ask:y=2*y+sum(s>>i&1 for i in queries[j])%2
                    record.append(y)
                    tree=kids[y]
                assert len(record)<=r and count<=5
                transcripts.add(tuple(record))
            assert len(transcripts)==27
            print(abc,r,queries[9:],sol)
            return
    print(abc,'impossible')

for a,b,c in product(range(4),repeat=3):
    if a>=b>=c and a+b<=3:run((a,b,c))
print('charged incl replay',units*2)
