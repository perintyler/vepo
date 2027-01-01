"""Independent literal traversal, menu realization, restriction and tie controls."""
from itertools import product
from functools import cache

def choose(rows):
    return min(((sum(r[i] for r in rows),i) for i in set.intersection(*map(set,rows))),
               default=(None,None))

def close(table,i):
    return {**table[i],i:0}

def fares(table,t):
    if isinstance(t,int):
        return table[t]
    out={}
    for i,a in t:
        for c,n in close(table,i).items():
            out[c]=min(out.get(c,a+n),a+n)
    return out

def menu(table,word):
    return choose([fares(table,t) for t in word])

def build(word):
    ps={}
    ids=[]
    for t in word:
        if isinstance(t,int):
            ids.append(t)
            continue
        ends=[]
        for i,a in t:
            assert a>0
            for _ in range(a-1):
                x=len(ps)+10
                ps[x]=[i]
                i=x
            ends.append(i)
        x=len(ps)+10
        ps[x]=ends
        ids.append(x)
    return ps,ids

def graph(table,ps,ids):
    @cache
    def paths(x):
        if x not in ps:
            return list(close(table,x).items())
        return [(x,0)]+[(c,n+1) for y in ps[x] for c,n in paths(y)]
    def lookup(x):
        if x not in ps:
            return table[x]
        row={}
        for i,a in paths(x):
            row[i]=min(row.get(i,a),a)
        return row
    return choose([lookup(i) for i in ids])

def thin(pair,word):
    answers=[menu(t,word) for t in pair]
    result=[]
    for t in word:
        if isinstance(t,int):
            result.append(t)
            continue
        arms=[]
        for tab,(_,c) in zip(pair,answers,strict=True):
            if c is None:
                continue
            _,arm=min((a+close(tab,i)[c],(i,a)) for i,a in t if c in close(tab,i))
            arms.append(arm)
        if not arms:
            return False
        result.append((arms[0],arms[-1]))
    assert answers==[menu(t,result) for t in pair]
    return True

def run():
    old=[{1:{0:1,1:q}} for q in [2,4]]
    for t in old:
        for k in range(2,30):
            assert menu(t,[1]*k)==(k,0)
            assert choose([close(t,1)]*k)==(0,1)
    assert [graph(t,{2:[1]},[1,2,2]) for t in old]==[(4,1),(5,0)]
    assert [graph(t,{2:[1]},[1,2]) for t in old]==[(3,0),(3,0)]
    print("literal mixed", [graph(t,{2:[1]},[1,2,2]) for t in old])
    pair=[{0:{1:3,2:2},3:{0:1,1:1+p,2:6+p}} for p in (0,5)]
    single=[0,3]+[((i,n),) for i in [0,3] for n in [1,2]]
    alphabet=single+[((0,a),(3,b)) for a,b in product([1,2,4],repeat=2)]
    counts=[0]*4
    for w in (w for k in range(2,5) for w in product(alphabet,repeat=k)):
        if not any(isinstance(t,int) for t in w):
            continue
        ps,ids=build(w)
        answers=[menu(t,w) for t in pair]
        assert answers==[graph(t,ps,ids) for t in pair]
        counts[0]+=1
        if all(t in single for t in w):
            assert answers[0][1]==answers[1][1]
            counts[1]+=1
    for a,b in [(1,1),(2,1)]:
        print("pair",a,b,[menu(t,[0,((0,a),(3,b))]) for t in pair])
    assert [menu(t,[0,((0,1),(3,1))]) for t in pair]==[(5,1),(5,2)]
    assert [menu(t,[0,((0,2),(3,1))]) for t in pair]==[(5,1),(6,2)]
    arms=[((0,1),(1,1),(2,3)),((2,2),(1,3),(0,4)),((0,1),(2,2))]
    for p in range(81):
        def tab(v):
            return {i:{j:x for j in range(4) if (x:=(v//(3**((i+j)%4)))%3)}
                    for i in range(3)}
        rows=[tab(p),tab((p*7+3)%81)]
        for w in product([0,1,2]+arms,repeat=3):
            if not any(isinstance(t,int) for t in w):
                continue
            counts[2]+=thin(rows,w)
            counts[3]+=1
    print("graph words, singleton checks, supported restrictions, attempts",counts)
    assert sum(counts)<1000000

if __name__=="__main__":
    run()
