from itertools import product
from collections import Counter
from random import Random
from math import factorial,comb
rng=Random(3801)
work=0
def compile(sites):
    transitions=[{}]
    final=[1]
    cur=0
    def node(edges,end):
        transitions.append(edges)
        final.append(end)
        return len(final)-1
    for site in reversed(sites):
        out={}
        end=0
        for w in site:
            if not w:
                end+=final[cur]
                for c,arcs in transitions[cur].items(): out.setdefault(c,Counter()).update(arcs)
            else:
                p=cur
                for c in reversed(w[1:]): p=node({c:Counter({p:1})},0)
                out.setdefault(w[0],Counter())[p]+=1
        cur=node(out,end)
    return transitions,final,cur

def moment(machine,L,r):
    global work
    arcs,ends,root=machine
    row={(root,)*r:1}
    for _ in range(L):
        fresh=Counter()
        for state,w in row.items():
            work+=1
            if work>2000000: raise OverflowError
            for letter in arcs[state[0]]:
                for edges in product(*(arcs[s].get(letter,{}).items() for s in state)):
                    work+=1
                    if work>2000000: raise OverflowError
                    ways=w
                    for j,v in edges: ways*=v
                    fresh[tuple(j for j,v in edges)]+=ways
        row=fresh
    answer=0
    for state,w in row.items():
        for s in state: w*=ends[s]
        answer+=w
    return answer

def distinct(sites,L,limit=4):
    machine=compile(sites)
    total=0
    binoms=[0]
    # r! S(j,r) ordered surjections, recurrence via previous size.
    onto=[1]
    for j in range(1,limit+2):
        onto=[0]+[r*((onto[r] if r<len(onto) else 0)+onto[r-1]) for r in range(1,j+1)]
        x=moment(machine,L,j)-sum(a*b for a,b in zip(onto,binoms))
        value,rem=divmod(x,onto[-1])
        assert not rem and value>=0
        if value==0: return j-1,total
        total+=(-1)**(j-1)*value
        binoms.append(value)
    return None

overflow=words=0
for j in range(120):
    sites=[tuple(rng.choice(['','0','1','00','01']) for _ in range(2)) for i in range(rng.randrange(9))]
    if j==0: sites=[('','')]*8
    L=rng.randrange(9) if j else 0
    table=Counter()
    for p in product(*sites):
        words+=1
        w=''.join(p)
        if len(w)==L: table[w]+=1
    k=max(table.values(),default=0)
    result=distinct(sites,L)
    assert result==((k,len(table)) if k<=4 else None)
    overflow+=int(k>4)
print(words,work,overflow)
