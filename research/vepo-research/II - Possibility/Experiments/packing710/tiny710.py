from bound710 import *
def tiny():
    rng=Random(710)
    tests=0
    for k in range(1,10):
        for _ in range(30):
            G={i:set() for i in range(k)}
            for a,b in combinations(range(k),2):
                if rng.randrange(3):G[a].add(b);G[b].add(a)
            got=optimize(G,Work())
            exact=max(len(c) for n in range(k+1) for c in combinations(range(k),n) if all(not G[i].intersection(c) for i in c))
            assert exact==len(got) and all(not G[i]&got for i in got)
            tests+=1
    print('graph',tests)
    clauses=[(-1,-2,-3)]
    opts=[1,2,3]
    g=graph(opts,clauses,Work())
    assert len(optimize(g,Work()))==3 and simplify_units(clauses+[(i,) for i in opts],Work()) is None
    print('triple',g)
def numbers():
    for name in ['greedy','bound','double']:
        raw=next(l for l in Path(__file__).with_name(name+'.log').read_text().splitlines() if l.startswith('cert '))
        t,s=json.loads(raw[5:])
        y,B,F,D,K=get()[:5]
        x={i:i in t for i in y}
        assert valid(x,B)
        sw={abs(v) for a,b,r in s for v in [a,b]}
        assert all(abs(a) not in sw for path,(a,b),n in K)
        assert not any(scope(q)&sw for q in D.values())
        assert all(any(abs(b)==i and holds(x,a) for path,(a,b),n in K) for i in sw)
        print("input",name,len(s),len(sw),len(t))
if __name__=='__main__':tiny();numbers()
